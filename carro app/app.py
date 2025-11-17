from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, UserMixin, login_required, login_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy  # Importa SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta'  # Cambia esto por una clave secreta segura

# Configuración de la base de datos (reemplaza con tu configuración)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///clientes.db'  # Usa SQLite para simplificar
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'  # Define la vista de inicio de sesión

# Define el modelo de usuario
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    def __init__(self, username, password):
        self.username = username
        self.password = password

# Define el modelo de cliente
class Cliente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    modelo_carro = db.Column(db.String(100))
    trabajo_realizado = db.Column(db.String(200))
    costo = db.Column(db.Float)

    def __init__(self, nombre, modelo_carro, trabajo_realizado, costo):
        self.nombre = nombre
        self.modelo_carro = modelo_carro
        self.trabajo_realizado = trabajo_realizado
        self.costo = costo

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('lista_clientes'))  # Redirige a la página principal
        else:
            return render_template('login.html', mensaje='Nombre de usuario o contraseña incorrectos')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def lista_clientes():
    clientes = Cliente.query.all()
    if clientes:
        return render_template('lista_clientes.html', clientes=clientes)
    else:
        return render_template('lista_clientes.html', clientes=[])  # Pasa una lista vacía

@app.route('/agregar_cliente', methods=['GET', 'POST'])
@login_required
def agregar_cliente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        modelo_carro = request.form['modelo_carro']
        trabajo_realizado = request.form['trabajo_realizado']
        costo = request.form['costo']
        nuevo_cliente = Cliente(nombre, modelo_carro, trabajo_realizado, costo)
        db.session.add(nuevo_cliente)
        db.session.commit()
        return redirect(url_for('lista_clientes'))
    return render_template('agregar_cliente.html')

@app.route('/buscar_cliente', methods=['GET', 'POST'])
@login_required
def buscar_cliente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        cliente = Cliente.query.filter_by(nombre=nombre).first()
        if cliente:
            return render_template('buscar_cliente.html', cliente=cliente)
        else:
            return render_template('buscar_cliente.html', mensaje='Cliente no encontrado')
    return render_template('buscar_cliente.html')

@app.route('/eliminar_cliente/<int:id>')
@login_required
def eliminar_cliente(id):
    cliente = Cliente.query.get(id)
    if cliente:
        db.session.delete(cliente)
        db.session.commit()
        return redirect(url_for('lista_clientes'))
    else:
        return "Cliente no encontrado"

if __name__ == '__main__':
    # Crea la base de datos si no existe
    with app.app_context():
        db.create_all()
        # Crea un usuario administrador si no existe
        if not User.query.filter_by(username='admin').first():
            admin = User('admin', generate_password_hash('admin'))
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)