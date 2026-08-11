from flask import Flask, render_template, request, redirect,session
from app.utils.helpers import *
from app.routes.cliente_route import cliente_bp
from app.routes.empleado_route import empleado_bp
from app.routes.auth_route import auth_bp
from dotenv import load_dotenv
# Base de datos
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
# --------
from app.database import db
from app.models.usuarios import Usuario
from app.models.cliente import Cliente
from app.models.cuenta import Cuenta
from app.models.tarjetas import Tarjeta
from app.models.denuncia_tarjeta import DenunciaTarjeta
from app.models.compra_tarjeta import CompraTarjeta
from app.models.empleado import Empleado
from app.models.extraccion_deposito import ExtraccionDeposito
from app.models.movimientos import Movimiento
from app.models.pago_prestamo import PagoPrestamo
from app.models.prestamo import Prestamo
from app.models.transferencia import Transferencia
import os


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# Configuración de la base de datos
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
migrate = Migrate(app, db)


# Registrar blueprints
app.register_blueprint(cliente_bp)
app.register_blueprint(empleado_bp)
app.register_blueprint(auth_bp)

# === Rutas del sitio ===
@app.route("/")
def inicio():
    return render_template("index.html")

@app.route("/sobre_nosotros")
def sobre_nosotros():
    return render_template("sobre_nosotros.html")


if __name__ == "__main__":
    app.run(debug=True)