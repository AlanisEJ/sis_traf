import sqlite3

def iniciar_db(path):

    conn = sqlite3.connect(path)

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trafico(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT,
        camara TEXT,
        track_id INTEGER,
        tipo TEXT,
        duracion REAL
    )
    """)

    conn.commit()

    return conn