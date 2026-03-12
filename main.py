import cv2
import numpy as np
import threading
import time
import os
from datetime import datetime

from config import RTSP, VEHICLE_CLASSES, VEHICLE_NAMES, FRAME_SKIP
from models.detector import Detector
from tracking.kalman import crear_kalman
from utils.contornos import simplificar_contorno
from utils.logger import guardar_log
from utils.zona import zona_trafico, mouse_callback
from utils.folders import crear_estructura
from utils.csv_logger import inicializar_csv, guardar_evento_csv

# ---------------- ESTRUCTURA DE CARPETAS ----------------
folders = crear_estructura()
LOG_FILE = f"{folders['logs']}/trafico.log"
CSV_FILE = inicializar_csv(folders["database"])

# Carpeta fija para zonas
BASE_ZONAS = "config/zonas"

# ---------------- CAMARA ----------------
camara_id = "cam_2"
camara_folder = os.path.join(BASE_ZONAS, camara_id)
os.makedirs(camara_folder, exist_ok=True)
ZONA_FILE = os.path.join(camara_folder, "zona.npy")

# ---------------- CAPTURA ----------------
cap = cv2.VideoCapture(RTSP)
if not cap.isOpened():
    print("Error abriendo video o RTSP")
    exit()

cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
cv2.namedWindow("Deteccion de Vehiculos", cv2.WINDOW_NORMAL)
cv2.setMouseCallback("Deteccion de Vehiculos", mouse_callback)

# ---------------- MODELO ----------------
detector = Detector()

# ---------------- VARIABLES ----------------
vehiculos_en_zona = {}
historial_centros = {}
entrada_zona = {}
vehiculos_previos = set()
kalman_filters = {}
tipo_vehiculo = {}
frame_for_detection = None
lock = threading.Lock()
frame_id = 0
vehicle_count = 0
status = "BAJO"
color = (0,255,0)
prev_time = time.time()

# ---------------- CARGA AUTOMATICA DE ZONA ----------------
if os.path.exists(ZONA_FILE):
    zona_trafico[:] = np.load(ZONA_FILE, allow_pickle=True).tolist()
    print(f"Zona cargada automaticamente: {ZONA_FILE}")

# ---------------- DETECCION THREAD ----------------
def detectar():
    global vehiculos_en_zona
    while True:
        try:
            if frame_for_detection is None:
                time.sleep(0.01)
                continue

            with lock:
                frame = frame_for_detection.copy()

            results = detector.detectar(frame)
            nuevos = {}

            if len(zona_trafico) >= 3:
                zona_np = np.array(zona_trafico, np.int32)

                for r in results:
                    if r.boxes.id is None or r.masks is None:
                        continue

                    ids = r.boxes.id.cpu().numpy()
                    clases = r.boxes.cls.cpu().numpy()
                    masks = r.masks.xy

                    for mask, track_id, cls in zip(masks, ids, clases):
                        if int(cls) not in VEHICLE_CLASSES:
                            continue

                        mask = np.array(mask, dtype=np.int32)
                        M = cv2.moments(mask)
                        if M["m00"] == 0:
                            continue

                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])

                        if cv2.pointPolygonTest(zona_np, (cx, cy), False) >= 0:
                            nuevos[int(track_id)] = (mask, cls, cx, cy)

            vehiculos_en_zona = nuevos

        except Exception as e:
            print(f"[THREAD DETECTOR ERROR] {e}")
            time.sleep(0.1)

threading.Thread(target=detectar, daemon=True).start()

# ---------------- LOOP PRINCIPAL ----------------
while True:
    try:
        ret, frame = cap.read()
        if not ret:
            print("[WARNING] Frame perdido. Intentando reconectar...")
            cap.release()
            time.sleep(2)
            cap = cv2.VideoCapture(RTSP)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
            continue

        frame = cv2.resize(frame, (1280,720))
        frame_id += 1

        if frame_id % FRAME_SKIP == 0:
            with lock:
                frame_for_detection = frame.copy()

        # ---------- DIBUJAR ZONA ----------
        for p in zona_trafico:
            cv2.circle(frame, tuple(p), 6, (0,255,255), -1)
        if len(zona_trafico) >= 3:
            pts = np.array(zona_trafico, np.int32)
            cv2.polylines(frame, [pts], True, (0,200,255), 2)

        vehiculos_actuales = set()

        for track_id, (mask, cls, cx, cy) in vehiculos_en_zona.items():
            vehiculos_actuales.add(track_id)
            tipo = VEHICLE_NAMES.get(int(cls), "Vehiculo")
            tipo_vehiculo.setdefault(track_id, tipo)

            # ---------- KALMAN ----------
            if track_id not in kalman_filters:
                kalman_filters[track_id] = crear_kalman(cx, cy)
            kf = kalman_filters[track_id]
            pred = kf.predict()
            kf.correct(np.array([[np.float32(cx)], [np.float32(cy)]]))
            px, py = int(pred[0]), int(pred[1])

            # ---------- CONTORNO ----------
            mask_simple = simplificar_contorno(mask)
            cv2.polylines(frame, [mask_simple], True, (0,255,0), 2)
            cv2.circle(frame, (px, py), 5, (0,255,255), -1)

            # ---------- TRAYECTORIA ----------
            historial_centros.setdefault(track_id, [])
            historial_centros[track_id].append((px, py))
            if len(historial_centros[track_id]) > 15:
                historial_centros[track_id].pop(0)
            for i in range(1, len(historial_centros[track_id])):
                cv2.line(frame,
                         historial_centros[track_id][i-1],
                         historial_centros[track_id][i],
                         (255,255,0), 2)

            # ---------- ENTRADA ZONA ----------
            entrada_zona.setdefault(track_id, time.time())
            cv2.putText(frame, tipo, (px, py-15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 2)

        # ---------- DETECTAR SALIDA ----------
        vehiculos_salieron = vehiculos_previos - vehiculos_actuales
        for vid in vehiculos_salieron:
            if vid in entrada_zona:
                duracion = time.time() - entrada_zona[vid]
                tipo = tipo_vehiculo.get(vid, "Vehiculo")

                # ---------- LOG Y CSV ----------
                try:
                    guardar_log(LOG_FILE, camara_id, vid, tipo, duracion)
                except Exception as e:
                    print(f"[LOG ERROR] {e}")

                try:
                    guardar_evento_csv(CSV_FILE, camara_id, vid, tipo, duracion)
                except Exception as e:
                    print(f"[CSV ERROR] {e}")

                del entrada_zona[vid]
                tipo_vehiculo.pop(vid, None)

        vehiculos_previos = vehiculos_actuales
        vehicle_count = len(vehiculos_actuales)

        # ---------- NIVEL TRAFICO ----------
        if vehicle_count <= 3:
            status, color = "BAJO", (0,255,0)
        elif vehicle_count <= 8:
            status, color = "MEDIO", (0,255,255)
        else:
            status, color = "ALTO", (0,0,255)

        # ---------- FPS ----------
        now = time.time()
        fps = 1 / (now - prev_time)
        prev_time = now

        # ---------- INFO EN PANTALLA ----------
        cv2.putText(frame, f"Vehiculos: {vehicle_count}", (30,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        cv2.putText(frame, f"TRAFICO: {status}", (30,80), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
        cv2.putText(frame, f"FPS: {int(fps)}", (30,120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

        cv2.imshow("Deteccion de Vehiculos", frame)
        key = cv2.waitKey(1)

        # ---------- TECLAS ----------
        if key == ord('s'):  # Guardar zona
            np.save(ZONA_FILE, np.array(zona_trafico))
            print(f"Zona guardada en {ZONA_FILE}")

        if key == ord('l'):  # Cargar zona
            if os.path.exists(ZONA_FILE):
                zona_trafico[:] = np.load(ZONA_FILE, allow_pickle=True).tolist()
                print(f"Zona cargada desde {ZONA_FILE}")

        if key == ord('c'):  # Limpiar zona
            zona_trafico.clear()
            print(f"Zona de {camara_id} borrada en memoria")

        if key == 27:  # ESC
            break

        time.sleep(0.001)  # Reduce CPU

    except Exception as e:
        print(f"[ERROR LOOP PRINCIPAL] {e}")
        time.sleep(0.1)

cap.release()
cv2.destroyAllWindows()