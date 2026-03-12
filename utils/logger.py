from datetime import datetime

def guardar_log(path, camara, track_id, tipo, duracion):

    ahora = datetime.now()

    linea = f"{ahora},{camara},{track_id},{tipo},{duracion:.2f}\n"

    with open(path,"a") as f:
        f.write(linea)