from ultralytics import YOLO
from config import DEVICE, MODEL_PATH, IMG_SIZE, CONF

class Detector:

    def __init__(self):

        self.model = YOLO(MODEL_PATH)

        self.model.to(DEVICE)

        if DEVICE != "cpu":
            self.model.model.half()

    def detectar(self, frame):

        results = self.model.track(
            frame,
            conf=CONF,
            persist=True,
            tracker="bytetrack.yaml",
            device=DEVICE,
            imgsz=IMG_SIZE
        )

        return results