from flask import Flask, render_template, request, redirect, url_for
import os

app = Flask(__name__)

ARCHIVO_CLIENTES = "clientes.txt"

# Crear el archivo clientes.txt si no existe
if not os.path.exists(ARCHIVO_CLIENTES):
    with open(ARCHIVO_CLIENTES, "w") as f:
        pass

def leer_clientes():
    clientes = []
    try:
        with open(ARCHIVO_CLIENTES, "r") as archivo:
            for linea in archivo:
                nombre, modelo_carro, trabajo_realizado, costo = linea.strip().split(",")
                clientes.append({"nombre": nombre, "modelo_carro": modelo_carro, "trabajo_realizado": trabajo_realizado, "costo": costo})
    except FileNotFoundError:
        pass  # El archivo se creará si no existe
    return clientes

def guardar_cliente(nombre, modelo_carro, trabajo_realizado, costo):
    with open(ARCHIVO_CLIENTES, "a") as archivo:
        archivo.write(f"{nombre},{modelo_carro},{trabajo_realizado},{costo}\n")

@app.route("/")
def index():
    clientes = leer_clientes()
    return render_template("lista_clientes.html", clientes=clientes)

@app.route("/agregar_cliente", methods=["GET", "POST"])
def agregar_cliente():
    if request.method == "POST":
        nombre = request.form["nombre"]
        modelo_carro = request.form["modelo_carro"]
        trabajo_realizado = request.form["trabajo_realizado"]
        costo = request.form["costo"]
        guardar_cliente(nombre, modelo_carro, trabajo_realizado, costo)
        return redirect(url_for("index"))
    else:
        return render_template("agregar_cliente.html")

@app.route("/buscar_cliente", methods=["GET", "POST"])
def buscar_cliente():
    resultados = []
    if request.method == "POST":
        termino_busqueda = request.form["termino_busqueda"].lower()
        clientes = leer_clientes()
        for cliente in clientes:
            if termino_busqueda in cliente["nombre"].lower() or termino_busqueda in cliente["modelo_carro"].lower():
                resultados.append(cliente)
    return render_template("buscar_cliente.html", resultados=resultados)

if __name__ == "__main__":
    app.run(debug=True)