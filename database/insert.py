from datetime import datetime

def guardar_evento(conn, camara, track_id, tipo, duracion):

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO trafico(fecha, camara, track_id, tipo, duracion)
        VALUES (%s,%s,%s,%s,%s)
    """,(
        datetime.now(),
        camara,
        track_id,
        tipo,
        duracion
    ))

    conn.commit()