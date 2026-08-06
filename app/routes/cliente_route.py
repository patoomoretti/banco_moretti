from flask import Blueprint, render_template, request, redirect, session,flash
from app.services.cliente_service import *
from app.models.cliente import Cliente
from app.models.cuenta import Cuenta
from app.models.tarjetas import Tarjeta
from app.utils.helpers import formatear
from app.utils.decorators import login_required,cliente_required

cliente_bp = Blueprint("cliente", __name__)

@cliente_bp.route("/cliente/inicio", methods=["GET"])
@cliente_required 
def cliente_inicio():
    dni = session.get("dni")
    datos = dashboard_cliente(dni)
    
    return render_template("cliente/usuario.html", **datos)
    

@cliente_bp.route("/cliente/depositar_dinero", methods=["GET", "POST"])
@cliente_required
def depositar():
    dni = session.get("dni")
    if request.method == "POST":
        saldo = int(request.form.get("saldo"))
        return depositar_dinero(dni,saldo)

    return render_template("cliente/depositar_dinero.html", mensaje=None)


@cliente_bp.route("/cliente/retirar_dinero", methods=["GET","POST"])
@cliente_required
def retirar():
    dni = session.get("dni")
    if request.method == "POST":
        monto = request.form.get("monto")
        return retirar_dinero(dni,monto)
        
    return render_template("cliente/retirar_dinero.html", mensaje=None)


@cliente_bp.route("/cliente/transferir_dinero", methods=["GET", "POST"])
@cliente_required
def transferir_view():
    dni = session.get("dni")
    if request.method == "POST":
        dni_destino = request.form.get("dni_destino")
        monto = int(request.form.get("monto"))
        return transferir_dinero(dni, dni_destino, monto)

    return render_template("cliente/transferir_dinero.html", mensaje=None)


@cliente_bp.route("/cliente/solicitar_prestamo",methods=["GET","POST"])
@cliente_required
def solicitar_prestamo_view():
    dni = session.get("dni")
    
    if request.method == "POST":
        monto = int(request.form.get("monto"))
        destino = request.form.get("destino")
        plazo = request.form.get("plazo")
        return solicitar_prestamo(dni,monto,destino,plazo)
     
    return render_template("cliente/solicitar_prestamo.html",mensaje=None)


@cliente_bp.route("/cliente/consumo_tarjeta", methods=["GET","POST"])
@cliente_required
def agregar_consumo():
    dni = session.get("dni")
    
    visa_c = Tarjeta.query.filter_by(dni=dni,marca="visa",tipo="credito").first()
    visa_d = Tarjeta.query.filter_by(dni=dni,marca="visa",tipo="debito").first()
    master_c = Tarjeta.query.filter_by(dni=dni,marca="master",tipo="credito").first()
    master_d = Tarjeta.query.filter_by(dni=dni,marca="master",tipo="debito").first()
    if request.method == "POST":
        producto = request.form.get("producto")
        importe = float(request.form.get("importe"))
        cuotas = int(request.form.get("cuotas"))
        producto_tarjeta = request.form.get("tipo_tarjeta")
        tipo, marca = producto_tarjeta.split("_")
        return agregar_consumo_tarjeta(dni, producto, importe, cuotas, marca,tipo)
    
    return render_template("cliente/agregar_consumo.html", visa_c=visa_c,visa_d=visa_d,master_c=master_c,master_d=master_d)


@cliente_bp.route("/cliente/pagar_tarjeta", methods=["GET", "POST"])
@cliente_required
def pagar():
    dni = session.get("dni")

    if request.method == "POST":
        tipo_pago = request.form.get("tipo_pago", "total")
        producto = request.form.get("tarjeta")
        monto = request.form.get("monto")

        datos = pagar_tarjeta(producto, monto, dni, tipo_pago)
        return render_template("cliente/pagar_tarjeta.html", **datos)

    datos = obtener_datos_pago_tarjeta(dni)
    return render_template("cliente/pagar_tarjeta.html", **datos)


@cliente_bp.route("/cliente/denuncia_robo_extravio")
@cliente_required
def denuncia_robo_extravio_view():
    dni = session.get("dni")

    return render_template("cliente/denuncia_robo_extravio.html")


@cliente_bp.route("/cliente/aumento_limite")
@cliente_required
def solicitar_aumento_limite_view():
    dni = session.get("dni")

    return render_template("cliente/aumento_limite_tarjeta.html")


@cliente_bp.route("/cliente/solicitud_caja_dolares")
@cliente_required
def solicitud_caja_dolares_view():
    dni = session.get("dni")
    
    return render_template("cliente/solicitud_caja_dolares.html")

@cliente_bp.route("/cliente/transferencias")
@cliente_required
def ver_transferencias():
    dni = session.get("dni")
    datos = obtener_transferencias_cliente(dni)

    return render_template("cliente/transferencias.html", **datos)
    
    
@cliente_bp.route("/cliente/movimientos", methods=["GET"])
@cliente_required
def movimientos_completos():
    dni = session.get("dni")
    datos = obtener_movimientos_cliente(dni)

    return render_template("cliente/movimientos.html", **datos)