import csv
import os
from datetime import datetime

def inicializar_csv(path):

    archivo = f"{path}/trafico.csv"

    if not os.path.exists(archivo):

        with open(archivo, "w", newline="") as f:

            writer = csv.writer(f)

            writer.writerow([
                "fecha",
                "camara",
                "track_id",
                "tipo",
                "duracion"
            ])

    return archivo


def guardar_evento_csv(csv_file, camara, track_id, tipo, duracion):

    with open(csv_file, "a", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            datetime.now(),
            camara,
            track_id,
            tipo,
            round(duracion,2)
        ])