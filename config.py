import torch

RTSP = "videoplayback.mp4"

DEVICE = 0 if torch.cuda.is_available() else "cpu"

MODEL_PATH = "models/yolov8m-seg.pt"

FRAME_SKIP = 1

IMG_SIZE = 640

CONF = 0.3

VEHICLE_CLASSES = [2,3,5,7]

VEHICLE_NAMES = {
    2:"Auto",
    3:"Moto",
    5:"Bus",
    7:"Camion"
}

LOG_FILE = "data/registro_trafico.log"