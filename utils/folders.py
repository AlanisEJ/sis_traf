import os
from datetime import datetime

def crear_estructura():

    fecha = datetime.now().strftime("%Y-%m-%d")

    base = f"data/{fecha}"

    logs = f"{base}/logs"
    db = f"{base}/database"
    export = f"{base}/export"

    os.makedirs(logs, exist_ok=True)
    os.makedirs(db, exist_ok=True)
    os.makedirs(export, exist_ok=True)

    return {
        "base": base,
        "logs": logs,
        "database": db,
        "export": export
    }