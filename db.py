import mysql.connector
from mysql.connector import Error


# Conexion con la base de datos
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="academico"
    )


# CARRERAS

def listar_carreras():
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("""
                SELECT c.id, c.nombre, c.descripcion, COUNT(e.id) AS total_estudiantes
                FROM carreras c
                LEFT JOIN estudiantes e ON e.carrera_id = c.id
                GROUP BY c.id, c.nombre, c.descripcion
                ORDER BY c.nombre
            """)
            return cur.fetchall()
    finally:
        con.close()


def listar_nombres_carreras():
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("SELECT id, nombre FROM carreras ORDER BY nombre")
            return cur.fetchall()
    finally:
        con.close()


def obtener_carrera(id):
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("SELECT * FROM carreras WHERE id = %s", (id,))
            return cur.fetchone()
    finally:
        con.close()


def existe_carrera(nombre, id_actual=0):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("SELECT id FROM carreras WHERE nombre = %s AND id != %s", (nombre, id_actual))
            return cur.fetchone() is not None
    finally:
        con.close()


def contar_estudiantes_carrera(id):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM estudiantes WHERE carrera_id = %s", (id,))
            return cur.fetchone()[0]
    finally:
        con.close()


def estudiantes_de_carrera(id):
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("SELECT * FROM estudiantes WHERE carrera_id = %s ORDER BY apellido", (id,))
            return cur.fetchall()
    finally:
        con.close()


def crear_carrera(nombre, descripcion):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("INSERT INTO carreras (nombre, descripcion) VALUES (%s, %s)",
                        (nombre, descripcion))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()


def actualizar_carrera(id, nombre, descripcion):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("UPDATE carreras SET nombre = %s, descripcion = %s WHERE id = %s",
                        (nombre, descripcion, id))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()


def eliminar_carrera(id):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("DELETE FROM carreras WHERE id = %s", (id,))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()


# ESTUDIANTES

def contar_estudiantes(buscar, carrera_id):
    sql = "SELECT COUNT(*) FROM estudiantes WHERE 1=1"
    valores = []
    if buscar:
        sql += " AND (apellido LIKE %s OR correo LIKE %s)"
        valores.append("%" + buscar + "%")
        valores.append("%" + buscar + "%")
    if carrera_id:
        sql += " AND carrera_id = %s"
        valores.append(carrera_id)

    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute(sql, valores)
            return cur.fetchone()[0]
    finally:
        con.close()


def listar_estudiantes(buscar, carrera_id, limite, desde):
    sql = """
        SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id, c.nombre AS carrera
        FROM estudiantes e
        INNER JOIN carreras c ON c.id = e.carrera_id
        WHERE 1=1
    """
    valores = []
    if buscar:
        sql += " AND (e.apellido LIKE %s OR e.correo LIKE %s)"
        valores.append("%" + buscar + "%")
        valores.append("%" + buscar + "%")
    if carrera_id:
        sql += " AND e.carrera_id = %s"
        valores.append(carrera_id)
    sql += " ORDER BY e.apellido LIMIT %s OFFSET %s"
    valores.append(limite)
    valores.append(desde)

    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute(sql, valores)
            return cur.fetchall()
    finally:
        con.close()


def obtener_estudiante(id):
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("SELECT * FROM estudiantes WHERE id = %s", (id,))
            return cur.fetchone()
    finally:
        con.close()


def existe_correo(correo, id_actual=0):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("SELECT id FROM estudiantes WHERE correo = %s AND id != %s", (correo, id_actual))
            return cur.fetchone() is not None
    finally:
        con.close()


def crear_estudiante(nombre, apellido, correo, carrera_id):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("INSERT INTO estudiantes (nombre, apellido, correo, carrera_id) VALUES (%s, %s, %s, %s)",
                        (nombre, apellido, correo, carrera_id))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()


def actualizar_estudiante(id, nombre, apellido, correo, carrera_id):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("UPDATE estudiantes SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s WHERE id = %s",
                        (nombre, apellido, correo, carrera_id, id))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()


def eliminar_estudiante(id):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("DELETE FROM estudiantes WHERE id = %s", (id,))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()
