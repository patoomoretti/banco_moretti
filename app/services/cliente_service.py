from app.models.transferencia import Transferencia
from app.models.movimientos import Movimiento
from app.models.cuenta import Cuenta
from app.models.tarjetas import Tarjeta
from app.models.compra_tarjeta import CompraTarjeta
from app.models.prestamo import Prestamo
from datetime import datetime
from app.utils.helpers import *
from flask import render_template
from app.database import db

def dashboard_cliente(dni):
    cliente = Cliente.query.filter_by(dni=dni).first()
    cuenta = Cuenta.query.filter_by(dni=dni).first()
    caja_ahorro = Cuenta.query.filter_by(dni=dni, tipo_cuenta="Caja de Ahorro").first()
    caja_ahorro_dolar = Cuenta.query.filter_by(dni=dni, tipo_cuenta="Caja de Ahorro Dolares").first()
    tarjeta_v_c = Tarjeta.query.filter_by(dni=dni, marca="visa", tipo="credito").first()
    tarjeta_v_d = Tarjeta.query.filter_by(dni=dni, marca="visa", tipo="debito").first()
    tarjeta_m_c = Tarjeta.query.filter_by(dni=dni, marca="master", tipo="credito").first()
    tarjeta_m_d = Tarjeta.query.filter_by(dni=dni, marca="master", tipo="debito").first()
    
    nombre_cliente = cliente.nombre
    
    if not cuenta:
        return {"mensaje": "⚠️ Todavia no posee una cuenta. Contactese a nuestro centro de atencion al cliente 0810-000-3100"}
        
    saldo_formateado_pesos = formatear(cuenta.saldo)
    saldo_formateado_dolar= formatear(cuenta.saldo_dolar or 0)
    
    visa_credito_disponible = visa_credito_limite = "0,00"
    visa_debito_disponible = visa_debito_limite = "0,00"
    master_credito_disponible = master_credito_limite = "0,00"
    master_debito_disponible = master_debito_limite = "0,00"
    
    if tarjeta_v_c:
        disponible_credito_visa = tarjeta_v_c.limite - tarjeta_v_c.consumos
        visa_credito_disponible = formatear(disponible_credito_visa)
        visa_credito_limite = formatear(tarjeta_v_c.limite)
        
    if tarjeta_v_d:
        disponible_debito_visa = tarjeta_v_d.limite - tarjeta_v_d.consumos
        visa_debito_disponible = formatear(disponible_debito_visa)
        visa_debito_limite = formatear(tarjeta_v_d.limite)

    if tarjeta_m_c:
        disponible_credito_master = tarjeta_m_c.limite - tarjeta_m_c.consumos
        master_credito_disponible = formatear(disponible_credito_master)
        master_credito_limite = formatear(tarjeta_m_c.limite)
        
    if tarjeta_m_d:
        disponible_debito_master = tarjeta_m_d.limite - tarjeta_m_d.consumos
        master_debito_disponible = formatear(disponible_debito_master)
        master_debito_limite = formatear(tarjeta_m_d.limite)

    return {"nombre":nombre_cliente,"cuenta":cuenta, "caja_ahorro":caja_ahorro,"caja_ahorro_dolar":caja_ahorro_dolar,"saldo_disponible":saldo_formateado_pesos,"saldo_disponible_dolar":saldo_formateado_dolar,"visa_credito_disponible":visa_credito_disponible,"visa_credito_limite":visa_credito_limite,"visa_debito_disponible":visa_debito_disponible,"visa_debito_limite":visa_debito_limite,"master_credito_disponible":master_credito_disponible,"master_credito_limite":master_credito_limite,"master_debito_disponible":master_debito_disponible,"master_debito_limite":master_debito_limite,"visa_credito":tarjeta_v_c,"visa_debito":tarjeta_v_d,"master_credito":tarjeta_m_c,"master_debito":tarjeta_m_d}
        

def depositar_dinero(dni,saldo):
    try:
        cuenta = Cuenta.query.filter_by(dni=dni).first()
        
        if not cuenta:
            return render_template("cliente/depositar_dinero.html", mensaje="⚠️ El cliente no posee una cuenta.")
        
        if saldo <= 0:
            return render_template("cliente/depositar_dinero.html", mensaje="❌ Tiene que ser mayor que 0.")
        
        fecha_hoy = datetime.now().strftime("%d-%m-%y  %H:%M")
        
        cuenta.saldo += saldo
        
        nuevo_movimiento = Movimiento(
            dni=cuenta.dni,
            tipo="Deposito",
            detalle="Deposito de dinero en cuenta",
            fecha=fecha_hoy,
            monto=saldo
        )
        
        db.session.add(nuevo_movimiento)
        db.session.commit()
        return render_template("cliente/depositar_dinero.html", mensaje="✅ Se ha depositado el dinero.")
    
    except Exception as e:
        db.session.rollback()
        return render_template("cliente/depositar_dinero.html", mensaje=f"❌ Error inesperado: {str(e)}")


def retirar_dinero(dni, monto):
    try:
        cuenta = Cuenta.query.filter_by(dni=dni).first()
        monto = float(monto)
        
        if not cuenta:
            return render_template("cliente/retirar_dinero.html", mensaje="⚠️ El cliente no existe.")
        
        if monto <= 0:
            return render_template("cliente/retirar_dinero.html", mensaje="❌ El monto tiene que ser mayor que 0.")
        
        if cuenta.saldo < monto:
            return render_template("cliente/retirar_dinero.html", mensaje="⚠️ Fondos insuficientes.")
        
        fecha_hoy = datetime.now().strftime("%d-%m-%y  %H:%M")
        cuenta.saldo -= monto
        
        nuevo_movimiento = Movimiento(
            dni=dni,
            tipo="Extraccion",
            detalle="Retiro de dinero en cuenta",
            fecha=fecha_hoy,
            monto=monto * -1
        )
        
        db.session.add(nuevo_movimiento)
        db.session.commit()
        return render_template("cliente/retirar_dinero.html", mensaje="✅ Retiro de dinero exitoso.")
    
    except Exception as e:
        db.session.rollback()
        return render_template("cliente/retirar_dinero.html", mensaje=f"❌ Error inesperado: {str(e)}")


def transferir_dinero(dni_origen, dni_destino, monto):
    '''
    Transferencia de dinero de una cuenta a otra verificando si existen las cuentas y que tenga saldo para poder hacerlo. Tambien se guarda cada transferencia realizada.
    '''
    try:
        cuenta_origen = Cuenta.query.filter_by(dni=dni_origen).first()
        cuenta_destino = Cuenta.query.filter_by(dni=dni_destino).first()
        fecha = datetime.now().strftime("%d-%m-%y  %H:%M")

        if cuenta_origen is None:
            return render_template("cliente/transferir_dinero.html", mensaje="⚠️ El DNI origen no existe.")
        elif cuenta_destino is None:
            return render_template("cliente/transferir_dinero.html", mensaje="⚠️ El DNI destino no existe.")
        
        if dni_origen == int(dni_destino):
            return render_template("cliente/transferir_dinero.html", mensaje="⚠️ No se puede transferir a uno mismo.")

        if monto <= 0:
            return render_template("cliente/transferir_dinero.html", mensaje="⚠️ El monto debe ser positivo.")
        if monto > cuenta_origen.saldo:
            return render_template("cliente/transferir_dinero.html", mensaje="❌ No cuenta con los fondos suficientes para hacer la transferencia.")

        tipo = "Transferencia"
        tipo_recibido = "Transferencia Recibida"
        detalle_env = f"Transferencia enviada a DNI {dni_destino}"
        detalle_rec = f"Transferencia recibida de DNI {dni_origen}"
        
        nueva_transferencia = Transferencia(
            dni_origen=dni_origen,
            dni_destino= dni_destino,
            monto= monto,
            fecha= fecha
        )
        
        nuevo_movimiento_origen = Movimiento(
            dni= dni_origen,
            tipo = tipo,
            detalle = detalle_env,
            fecha = fecha,
            monto = monto * -1
        )
        
        nuevo_movimiento_destino = Movimiento(
            dni = dni_destino,
            tipo = tipo_recibido,
            detalle = detalle_rec,
            fecha = fecha,
            monto = monto
        )

        cuenta_origen.saldo -= monto
        cuenta_destino.saldo += monto
        
        db.session.add(nueva_transferencia)
        db.session.add(nuevo_movimiento_origen)
        db.session.add(nuevo_movimiento_destino)
        db.session.commit()
        return render_template("cliente/transferir_dinero.html", mensaje="✅ Transferencia realizada.")
    
    except Exception as e:
        db.session.rollback()
        return render_template("cliente/transferir_dinero.html", mensaje=f"❌ Error inesperado: {str(e)}")


def solicitar_prestamo(dni,monto,destino,plazo):
    '''
        Simula un prestamo y si esta de acuerdo lo solicita
    '''
    try:
        prestamo = Prestamo.query.filter_by(dni=dni,estado="activo").first()
        
        if prestamo:
            return render_template("cliente/solicitar_prestamo.html", mensaje="⚠️ Ya posee un prestamo. ")
        
        if monto <= 0:
            return render_template("cliente/solicitar_prestamo.html", mensaje="❌ El monto debe ser mayor a 0.")

        if plazo == 12:
            tna = 0.45
        elif plazo == 24:
            tna = 0.55
        elif plazo == 36:
            tna = 0.65
        elif plazo == 48:
            tna = 0.75
        else:
            return render_template("cliente/solicitar_prestamo.html", mensaje="❌ Plazo no valido.")
                
        interes_total = monto * tna
        total = monto + interes_total
        monto_cuota = total / plazo

        ahora = datetime.now()

        mes_fin = ahora.month + plazo
        anio_fin = ahora.year

        while mes_fin > 12:
            mes_fin -= 12
            anio_fin += 1

        fecha_solicitud = ahora.strftime("%d-%m-%y")
        fecha_fin = f"{mes_fin:02d}-{anio_fin}"
        
        nuevo_prestamo = Prestamo(
            dni=dni,
            monto_solicitado=monto,
            monto_cuota=monto_cuota,
            cuotas_totales=plazo,
            cuotas_pagas=0,
            tasa_interes=tna,
            motivo=destino,
            fecha_solicitud=fecha_solicitud,
            total=total,
            estado="activo",
            fecha_fin=fecha_fin
        )
        
        db.session.add(nuevo_prestamo)
        db.session.commit()
        return render_template("cliente/solicitar_prestamo.html", mensaje="✅ Se ha enviado la solicitud")
    
    except Exception as e:
        db.session.rollback()
        return render_template("cliente/solicitar_prestamo.html", mensaje=f"❌ Error inesperado: {str(e)}")


def agregar_consumo_tarjeta(dni, producto, importe, cuotas, marca, tipo):
    try:
        tarjeta = Tarjeta.query.filter_by(dni=dni,marca=marca,tipo=tipo).first()

        if not tarjeta:
            return render_template("cliente/agregar_consumo.html",mensaje="❌ No tienes activa esa tarjeta.")

        if importe <= 0:
            return render_template("cliente/agregar_consumo.html",mensaje="❌ El importe debe ser mayor a cero.")

        intereses = 0

        if cuotas == 3:
            intereses = importe * 0.10
        elif cuotas == 6:
            intereses = importe * 0.20
        elif cuotas == 12:
            intereses = importe * 0.30

        importe_final = importe + intereses

        if tarjeta.consumos + importe_final > tarjeta.limite:
            return render_template("cliente/agregar_consumo.html",mensaje="❌ No posee límite disponible.")

        importe_cuota = importe_final / cuotas
        tarjeta.consumos += importe_final
        ahora = datetime.now()

        nuevo_consumo = CompraTarjeta(
            dni=dni,
            tarjeta_id=tarjeta.id,
            producto=producto,
            importe=round(importe_final, 2),
            importe_cuota=round(importe_cuota, 2),
            cuotas_totales=cuotas,
            cuota_actual=1,
            fecha=ahora.strftime("%d/%m/%Y"),
            periodo=ahora.strftime("%Y-%m")
        )

        db.session.add(nuevo_consumo)
        db.session.commit()

        return render_template("cliente/agregar_consumo.html",mensaje="✅ Compra realizada con éxito.")
    
    except Exception as e:
        db.session.rollback()
        return render_template("cliente/agregar_consumo.html",mensaje=f"❌ Error inesperado: {str(e)}")   


def obtener_datos_pago_tarjeta(dni):
    visa = Tarjeta.query.filter_by(dni=dni, marca="visa", tipo="credito").first()
    master = Tarjeta.query.filter_by(dni=dni, marca="master", tipo="credito").first()

    deuda_visa = 0
    deuda_master = 0

    if visa:
        deuda_visa = visa.consumos

    if master:
        deuda_master = master.consumos

    return {"mensaje": None,"deuda_visa": deuda_visa,"deuda_master": deuda_master}
    
    
def pagar_tarjeta(producto, monto, dni, tipo_pago):
    try:
        tipo, marca = producto.split("_")

        cuenta = Cuenta.query.filter_by(dni=dni).first()
        tarjeta = Tarjeta.query.filter_by(dni=dni, marca=marca, tipo=tipo).first()

        datos = obtener_datos_pago_tarjeta(dni)

        if not tarjeta:
            datos["mensaje"] = "⚠️ No posee esa tarjeta."
            return datos

        if tarjeta.consumos <= 0:
            datos["mensaje"] = "⚠️ No tiene consumos realizados."
            return datos

        deuda = tarjeta.consumos

        if tipo_pago == "total":

            if cuenta.saldo < deuda:
                datos["mensaje"] = "❌ No dispone de saldo suficiente."
                return datos

            cuenta.saldo -= deuda
            tarjeta.consumos = 0

            detalle = "Pago Total"
            monto_mov = deuda

        if tipo_pago == "parcial":

            monto = float(monto)

            if monto > deuda:
                datos["mensaje"] = "❌ No se puede pagar más que la deuda."
                return datos

            if cuenta.saldo < monto:
                datos["mensaje"] = "❌ No dispone de saldo suficiente."
                return datos

            cuenta.saldo -= monto
            tarjeta.consumos -= monto

            detalle = "Pago Parcial"
            monto_mov = monto

        if marca == "visa":
            tipo_mov = "Pago Tarjeta Visa Credito"
        else:
            tipo_mov = "Pago Tarjeta Master Credito"

        nuevo_pago = Movimiento(
            dni=dni,
            tipo=tipo_mov,
            detalle=detalle,
            fecha=datetime.now().strftime("%d-%m-%y %H:%M"),
            monto=-monto_mov
        )

        db.session.add(nuevo_pago)
        db.session.commit()

        datos = obtener_datos_pago_tarjeta(dni)
        datos["mensaje"] = f"✅ Pago de tarjeta {marca.upper()} realizado con éxito."

        return datos

    except Exception as e:
        db.session.rollback()

        datos = obtener_datos_pago_tarjeta(dni)
        datos["mensaje"] = f"❌ Error inesperado: {str(e)}"

        return datos
    
    
def obtener_transferencias_cliente(dni):
    transferencias_finales = []

    enviadas = Transferencia.query.filter_by(dni_origen=dni).all()

    for t in enviadas:
        datos_transferencia = {
            "dni_destino": t.dni_destino,
            "monto": t.monto,
            "fecha": t.fecha,
            "es_recepcion": False
        }

        transferencias_finales.append(datos_transferencia)

    recibidas = Transferencia.query.filter_by(dni_destino=dni).all()

    for t in recibidas:
        datos_transferencia = {
            "dni_origen": t.dni_origen,
            "monto": t.monto,
            "fecha": t.fecha,
            "es_recepcion": True
        }

        transferencias_finales.append(datos_transferencia)

    transferencias_finales.sort(key=lambda x: x["fecha"], reverse=True)

    return {"transferencias": transferencias_finales}


def obtener_movimientos_cliente(dni):
    movimientos = Movimiento.query.filter_by(dni=dni).all()
    movimientos_lista = []

    for m in movimientos:
        movimiento = {
            "tipo": m.tipo,
            "detalle": m.detalle,
            "fecha": m.fecha,
            "monto": m.monto
        }

        movimientos_lista.append(movimiento)

    movimientos_lista.sort(key=lambda x: x["fecha"], reverse=True)

    return {"movimientos": movimientos_lista}
    