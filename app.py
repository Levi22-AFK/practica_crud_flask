import math
import re

from flask import Flask, render_template, request, redirect, url_for, flash, abort
from mysql.connector import Error

import db

app = Flask(__name__)
app.config["SECRET_KEY"] = "practica2_inf133"

POR_PAGINA = 5


# VALIDACIONES 

def validar_carrera(nombre, descripcion, id_actual=0):
    errores = {}
    if nombre == "":
        errores["nombre"] = "El nombre es obligatorio."
    elif len(nombre) > 100:
        errores["nombre"] = "El nombre puede tener máximo 100 caracteres."
    elif db.existe_carrera(nombre, id_actual):
        errores["nombre"] = "Ya existe una carrera con ese nombre."

    if len(descripcion) > 255:
        errores["descripcion"] = "La descripción puede tener máximo 255 caracteres."
    return errores


def validar_estudiante(datos, id_actual=0):
    errores = {}
    if datos["nombre"] == "":
        errores["nombre"] = "El nombre es obligatorio."
    elif len(datos["nombre"]) > 80:
        errores["nombre"] = "El nombre puede tener máximo 80 caracteres."

    if datos["apellido"] == "":
        errores["apellido"] = "El apellido es obligatorio."
    elif len(datos["apellido"]) > 80:
        errores["apellido"] = "El apellido puede tener máximo 80 caracteres."

    if datos["correo"] == "":
        errores["correo"] = "El correo es obligatorio."
    elif len(datos["correo"]) > 120:
        errores["correo"] = "El correo puede tener máximo 120 caracteres."
    elif not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", datos["correo"]):
        errores["correo"] = "El correo no tiene un formato válido."
    elif db.existe_correo(datos["correo"], id_actual):
        errores["correo"] = "Ese correo ya está registrado."

    if datos["carrera_id"] == "":
        errores["carrera_id"] = "Seleccione una carrera."
    elif not datos["carrera_id"].isdigit() or db.obtener_carrera(int(datos["carrera_id"])) is None:
        errores["carrera_id"] = "La carrera elegida no existe."
    return errores


@app.route("/")
def home():
    return redirect(url_for("listar_carreras"))


# CARRERAS 

@app.route("/carreras")
def listar_carreras():
    carreras = db.listar_carreras()
    return render_template("carreras/lista.html", carreras=carreras)


@app.route("/carreras/nueva", methods=["GET", "POST"])
def crear_carrera():
    datos = {"nombre": "", "descripcion": ""}
    errores = {}
    if request.method == "POST":
        datos["nombre"] = request.form["nombre"].strip()
        datos["descripcion"] = request.form["descripcion"].strip()
        errores = validar_carrera(datos["nombre"], datos["descripcion"])
        if not errores:
            try:
                db.crear_carrera(datos["nombre"], datos["descripcion"] or None)
                flash("Carrera creada correctamente.", "success")
                return redirect(url_for("listar_carreras"))
            except Error as e:
                flash("Error al guardar la carrera: " + str(e), "danger")
        else:
            flash("No se pudo guardar, revise los datos del formulario.", "danger")
    return render_template("carreras/form.html", datos=datos, errores=errores,
                           titulo="Nueva carrera", accion=url_for("crear_carrera"))


@app.route("/carreras/<int:id>")
def detalle_carrera(id):
    carrera = db.obtener_carrera(id)
    if carrera is None:
        abort(404)
    estudiantes = db.estudiantes_de_carrera(id)
    return render_template("carreras/detalle.html", carrera=carrera, estudiantes=estudiantes)


@app.route("/carreras/<int:id>/editar", methods=["GET", "POST"])
def editar_carrera(id):
    carrera = db.obtener_carrera(id)
    if carrera is None:
        abort(404)
    datos = {"nombre": carrera["nombre"], "descripcion": carrera["descripcion"] or ""}
    errores = {}
    if request.method == "POST":
        datos["nombre"] = request.form["nombre"].strip()
        datos["descripcion"] = request.form["descripcion"].strip()
        errores = validar_carrera(datos["nombre"], datos["descripcion"], id)
        if not errores:
            try:
                db.actualizar_carrera(id, datos["nombre"], datos["descripcion"] or None)
                flash("Carrera actualizada correctamente.", "success")
                return redirect(url_for("listar_carreras"))
            except Error as e:
                flash("Error al actualizar la carrera: " + str(e), "danger")
        else:
            flash("No se pudo guardar, revise los datos del formulario.", "danger")
    return render_template("carreras/form.html", datos=datos, errores=errores,
                           titulo="Editar carrera", accion=url_for("editar_carrera", id=id))


@app.route("/carreras/<int:id>/eliminar", methods=["POST"])
def eliminar_carrera(id):
    carrera = db.obtener_carrera(id)
    if carrera is None:
        abort(404)
    if db.contar_estudiantes_carrera(id) > 0:
        flash("No se puede eliminar la carrera " + carrera["nombre"] +
              " porque tiene estudiantes registrados.", "warning")
    else:
        try:
            db.eliminar_carrera(id)
            flash("Carrera eliminada correctamente.", "success")
        except Error as e:
            flash("Error al eliminar la carrera: " + str(e), "danger")
    return redirect(url_for("listar_carreras"))


# ESTUDIANTES 

@app.route("/estudiantes")
def listar_estudiantes():
    q = request.args.get("q", "").strip()
    carrera_id = request.args.get("carrera", type=int)
    pagina = request.args.get("pagina", 1, type=int)

    total = db.contar_estudiantes(q, carrera_id)
    total_paginas = math.ceil(total / POR_PAGINA)
    if total_paginas == 0:
        total_paginas = 1
    if pagina < 1:
        pagina = 1
    if pagina > total_paginas:
        pagina = total_paginas

    desde = (pagina - 1) * POR_PAGINA
    estudiantes = db.listar_estudiantes(q, carrera_id, POR_PAGINA, desde)
    carreras = db.listar_nombres_carreras()
    return render_template("estudiantes/lista.html", estudiantes=estudiantes, carreras=carreras,
                           q=q, carrera_id=carrera_id, pagina=pagina,
                           total=total, total_paginas=total_paginas)


@app.route("/estudiantes/nuevo", methods=["GET", "POST"])
def crear_estudiante():
    carreras = db.listar_nombres_carreras()
    # si viene desde el detalle de una carrera, esa carrera ya sale seleccionada
    datos = {"nombre": "", "apellido": "", "correo": "", "carrera_id": request.args.get("carrera", "")}
    errores = {}
    if request.method == "POST":
        datos = {
            "nombre": request.form["nombre"].strip(),
            "apellido": request.form["apellido"].strip(),
            "correo": request.form["correo"].strip().lower(),
            "carrera_id": request.form["carrera_id"],
        }
        errores = validar_estudiante(datos)
        if not errores:
            try:
                db.crear_estudiante(datos["nombre"], datos["apellido"], datos["correo"],
                                    int(datos["carrera_id"]))
                flash("Estudiante creado correctamente.", "success")
                return redirect(url_for("listar_estudiantes"))
            except Error as e:
                flash("Error al guardar el estudiante: " + str(e), "danger")
        else:
            flash("No se pudo guardar, revise los datos del formulario.", "danger")
    return render_template("estudiantes/form.html", datos=datos, errores=errores, carreras=carreras,
                           titulo="Nuevo estudiante", accion=url_for("crear_estudiante"))


@app.route("/estudiantes/<int:id>/editar", methods=["GET", "POST"])
def editar_estudiante(id):
    estudiante = db.obtener_estudiante(id)
    if estudiante is None:
        abort(404)
    carreras = db.listar_nombres_carreras()
    datos = {
        "nombre": estudiante["nombre"],
        "apellido": estudiante["apellido"],
        "correo": estudiante["correo"],
        "carrera_id": str(estudiante["carrera_id"]),
    }
    errores = {}
    if request.method == "POST":
        datos = {
            "nombre": request.form["nombre"].strip(),
            "apellido": request.form["apellido"].strip(),
            "correo": request.form["correo"].strip().lower(),
            "carrera_id": request.form["carrera_id"],
        }
        errores = validar_estudiante(datos, id)
        if not errores:
            try:
                db.actualizar_estudiante(id, datos["nombre"], datos["apellido"], datos["correo"],
                                         int(datos["carrera_id"]))
                flash("Estudiante actualizado correctamente.", "success")
                return redirect(url_for("listar_estudiantes"))
            except Error as e:
                flash("Error al actualizar el estudiante: " + str(e), "danger")
        else:
            flash("No se pudo guardar, revise los datos del formulario.", "danger")
    return render_template("estudiantes/form.html", datos=datos, errores=errores, carreras=carreras,
                           titulo="Editar estudiante", accion=url_for("editar_estudiante", id=id))


@app.route("/estudiantes/<int:id>/eliminar", methods=["POST"])
def eliminar_estudiante(id):
    estudiante = db.obtener_estudiante(id)
    if estudiante is None:
        abort(404)
    try:
        db.eliminar_estudiante(id)
        flash("Estudiante eliminado correctamente.", "success")
    except Error as e:
        flash("Error al eliminar el estudiante: " + str(e), "danger")
    return redirect(url_for("listar_estudiantes"))


# ---------------- ERROR 404 ----------------

@app.errorhandler(404)
def pagina_no_encontrada(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
