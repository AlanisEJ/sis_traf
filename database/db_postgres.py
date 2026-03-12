import psycopg2

def conectar_db():

    conn = psycopg2.connect(
        host="localhost",
        database="trafico_ai",
        user="postgres",
        password="tu_password",
        port="5432"
    )

    return conn
def crear_tabla(conn):

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trafico(
        id SERIAL PRIMARY KEY,
        fecha TIMESTAMP,
        camara VARCHAR(50),
        track_id INTEGER,
        tipo VARCHAR(20),
        duracion REAL
    );
    """)

    conn.commit()