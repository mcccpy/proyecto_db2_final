from datetime import datetime

from bson import ObjectId
from flask import Blueprint, render_template, request, redirect, url_for, flash

from models.usuario import Usuario
from models.venta import Venta, METODOS_PAGO
from models.auto import a_numero, calcular_descuento
from routes import get_db, revisar_conexion, buscar_por_id

ventas_bp = Blueprint('ventas', __name__, url_prefix='/ventas')
ventas_bp.before_request(revisar_conexion)


class UnidadNoDisponible(Exception):
    """Se lanza si la unidad ya se vendió (por ejemplo, otra persona la vendió un momento antes)."""


def unidades_disponibles():
    """Lista de unidades en stock de todos los modelos, para el formulario de venta."""
    opciones = []
    for auto in get_db()['modelos_autos'].find({'unidades.estado': 'disponible'}).sort('marca', 1):
        descuento, monto = calcular_descuento(auto)
        precio = f"$ {auto['precio_base'] - monto:,.2f}"
        if descuento:
            precio += f" (oferta {descuento['codigo']}, antes $ {auto['precio_base']:,.2f})"
        for u in auto.get('unidades', []):
            if u.get('estado') == 'disponible':
                opciones.append({
                    # El valor junta el _id del modelo y el unidad_id: "modelo|unidad"
                    'valor': f"{auto['_id']}|{u['unidad_id']}",
                    'texto': f"{auto['marca']} {auto['modelo']} {auto['anio']} · {u.get('color', '')} · "
                             f"{u.get('equipamiento', '')} · VIN {u['vin']} · {precio}",
                })
    return opciones


def mostrar_formulario(form):
    usuarios = get_db()['usuarios']
    return render_template('ventas/form.html', form=form, unidades=unidades_disponibles(),
                           clientes=list(usuarios.find({'rol': 'comprador'}).sort('nombre', 1)),
                           vendedores=list(usuarios.find({'rol': 'vendedor'}).sort('nombre', 1)),
                           metodos=METODOS_PAGO)


# ---------- LISTA ----------
@ventas_bp.route('/', strict_slashes=False)
def lista():
    consulta = {}
    solo_pendientes = request.args.get('filtro') == 'plazos'
    if solo_pendientes:
        # R13: ventas a plazos que todavía tienen cuotas por pagar
        consulta = {'pago.metodo': 'financiamiento', 'estado_venta': 'pendiente_pago'}
    ventas = list(get_db()['ventas'].find(consulta).sort('fecha_venta', -1))
    return render_template('ventas/lista.html', ventas=ventas, metodos=METODOS_PAGO,
                           solo_pendientes=solo_pendientes)


# ---------- NUEVA VENTA (R5, R6) ----------
@ventas_bp.route('/new', methods=['GET', 'POST'])
def nueva():
    db = get_db()

    if request.method == 'GET':
        # ?unidad=modelo|unidad llega desde el botón "Vender" del detalle del auto
        return mostrar_formulario({'unidad': request.args.get('unidad', ''), 'cliente_id': ''})

    form = request.form
    errores = []

    # 1) Unidad elegida: "modelo_id|unidad_id"
    partes = form.get('unidad', '').split('|')
    if len(partes) != 2 or not all(ObjectId.is_valid(p) for p in partes):
        errores.append('Elige la unidad que se vende.')
        auto = unidad = None
    else:
        modelo_id, unidad_id = ObjectId(partes[0]), ObjectId(partes[1])
        auto = db['modelos_autos'].find_one({'_id': modelo_id})
        unidad = next((u for u in (auto or {}).get('unidades', []) if u.get('unidad_id') == unidad_id), None)
        if unidad is None or unidad.get('estado') != 'disponible':
            errores.append('La unidad elegida ya no está disponible.')

    # 2) Cliente: uno existente o uno nuevo (R6)
    cliente = None
    cliente_nuevo = None
    if form.get('cliente_id') == 'nuevo':
        cliente_nuevo, errores_cliente = Usuario.desde_formulario(form, prefijo='cliente_')
        errores += errores_cliente
    elif ObjectId.is_valid(form.get('cliente_id', '')):
        cliente = db['usuarios'].find_one({'_id': ObjectId(form['cliente_id']), 'rol': 'comprador'})
    if cliente is None and cliente_nuevo is None and not errores:
        errores.append('Elige un cliente o registra uno nuevo.')

    # 3) Vendedor
    vendedor = None
    if ObjectId.is_valid(form.get('vendedor_id', '')):
        vendedor = db['usuarios'].find_one({'_id': ObjectId(form['vendedor_id']), 'rol': 'vendedor'})
    if vendedor is None:
        errores.append('Elige el vendedor.')

    # 4) Forma de pago
    metodo = form.get('metodo', '')
    cuotas = None
    if metodo not in METODOS_PAGO:
        errores.append('Elige la forma de pago.')
    elif metodo == 'financiamiento':
        cuotas = a_numero(form.get('cuotas'), int, 'Cuotas', errores, obligatorio=True)
        if cuotas is not None and not (2 <= cuotas <= 60):
            errores.append('Las cuotas deben ser entre 2 y 60.')

    if errores:
        for e in errores:
            flash(e, 'danger')
        return mostrar_formulario(form)

    # 5) Guardar todo en una TRANSACCIÓN: o se hacen todas las operaciones o ninguna.
    def registrar_venta(session):
        nonlocal cliente
        if cliente_nuevo is not None:
            doc = cliente_nuevo.to_db()
            doc['_id'] = db['usuarios'].insert_one(doc, session=session).inserted_id
            cliente = doc

        # Marcamos la unidad como vendida con el operador posicional $.
        # $elemMatch exige que siga "disponible": si alguien la vendió antes, no se modifica nada.
        resultado = db['modelos_autos'].update_one(
            {'_id': auto['_id'],
             'unidades': {'$elemMatch': {'unidad_id': unidad['unidad_id'], 'estado': 'disponible'}}},
            {'$set': {'unidades.$.estado': 'vendido'}},
            session=session)
        if resultado.modified_count == 0:
            raise UnidadNoDisponible()  # cancela la transacción (no se guarda el cliente ni la venta)

        numero = db['ventas'].count_documents({}, session=session) + 1
        factura = f"FAC-{datetime.now().year}-{numero:05d}"
        venta = Venta(factura, cliente, vendedor, auto, unidad, metodo, cuotas)
        return db['ventas'].insert_one(venta.to_db(), session=session).inserted_id

    try:
        with db.client.start_session() as session:
            venta_id = session.with_transaction(registrar_venta)
    except UnidadNoDisponible:
        flash('La unidad ya fue vendida. Elige otra.', 'danger')
        return mostrar_formulario(form)

    flash('Venta registrada. La unidad quedó como vendida y se descontó del stock.', 'success')
    return redirect(url_for('ventas.detalle', id=venta_id))


# ---------- DETALLE ----------
@ventas_bp.route('/<id>')
def detalle(id):
    venta = buscar_por_id('ventas', id)
    return render_template('ventas/detalle.html', venta=venta, metodos=METODOS_PAGO)


# ---------- PAGO DE CUOTA (R13) ----------
@ventas_bp.route('/<id>/pagar-cuota', methods=['POST'])
def pagar_cuota(id):
    venta = buscar_por_id('ventas', id)
    ventas = get_db()['ventas']

    # $inc suma 1 a las cuotas pagadas, solo si todavía quedan cuotas pendientes ($expr compara dos campos)
    resultado = ventas.update_one(
        {'_id': venta['_id'], 'pago.metodo': 'financiamiento',
         '$expr': {'$lt': ['$pago.plazos.cuotas_pagadas', '$pago.plazos.cuotas']}},
        {'$inc': {'pago.plazos.cuotas_pagadas': 1}})

    if resultado.modified_count == 0:
        flash('Esta venta no tiene cuotas pendientes.', 'warning')
    else:
        # Si con este pago se completaron todas las cuotas, la venta pasa a "completada"
        ventas.update_one(
            {'_id': venta['_id'], '$expr': {'$eq': ['$pago.plazos.cuotas_pagadas', '$pago.plazos.cuotas']}},
            {'$set': {'estado_venta': 'completada'}})
        flash('Pago de cuota registrado.', 'success')
    return redirect(url_for('ventas.detalle', id=id))
