from bson import ObjectId
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort

from models.auto import estado_descuento
from models.oferta import Oferta, TIPOS
from routes import get_db, revisar_conexion, buscar_por_id

# Las ofertas son el array "descuentos" embebido en cada modelo de auto (no hay colección "ofertas")
ofertas_bp = Blueprint('ofertas', __name__, url_prefix='/ofertas')
ofertas_bp.before_request(revisar_conexion)


def modelos():
    return get_db()['modelos_autos']


def buscar_oferta(modelo_id, codigo):
    """Devuelve (auto, oferta). Si el modelo o el código no existen → 404."""
    auto = buscar_por_id('modelos_autos', modelo_id)
    oferta = next((d for d in auto.get('descuentos', []) if d.get('codigo') == codigo), None)
    if oferta is None:
        abort(404)
    return auto, oferta


def mostrar_formulario(form, auto=None):
    autos = list(modelos().find({}, {'marca': 1, 'modelo': 1, 'anio': 1, 'precio_base': 1}).sort('marca', 1))
    return render_template('ofertas/form.html', form=form, auto=auto, autos=autos, tipos=TIPOS)


# ---------- LISTA ----------
@ofertas_bp.route('/', strict_slashes=False)
def lista():
    # $unwind convierte cada elemento del array descuentos en un documento aparte,
    # así podemos listar todas las ofertas de todos los modelos en una sola tabla
    pipeline = [
        {'$unwind': '$descuentos'},
        {'$project': {
            'auto_nombre': {'$concat': ['$marca', ' ', '$modelo']},
            'precio_base': 1,
            'oferta': '$descuentos',
        }},
        {'$sort': {'oferta.fecha_fin': -1}},
    ]
    ofertas = list(modelos().aggregate(pipeline))
    for o in ofertas:
        o['estado'] = estado_descuento(o['oferta'])
    return render_template('ofertas/lista.html', ofertas=ofertas, tipos=TIPOS)


# ---------- NUEVA ----------
@ofertas_bp.route('/new', methods=['GET', 'POST'])
def nueva():
    if request.method == 'GET':
        # ?modelo_id= permite llegar con el modelo ya elegido desde el detalle del auto
        return mostrar_formulario({'modelo_id': request.args.get('modelo_id', ''), 'tipo': 'porcentaje', 'activo': 'on'})

    form = request.form
    modelo_id = form.get('modelo_id', '')
    auto = modelos().find_one({'_id': ObjectId(modelo_id)}) if ObjectId.is_valid(modelo_id) else None
    if auto is None:
        flash('Elige el modelo de auto.', 'danger')
        return mostrar_formulario(form)

    oferta, errores = Oferta.desde_formulario(form, auto['precio_base'])
    if oferta and any(d.get('codigo') == oferta.codigo for d in auto.get('descuentos', [])):
        errores.append('Ese modelo ya tiene una oferta con ese código.')
    if errores:
        for e in errores:
            flash(e, 'danger')
        return mostrar_formulario(form)

    # $push agrega la oferta al final del array descuentos del modelo
    modelos().update_one({'_id': auto['_id']}, {'$push': {'descuentos': oferta.to_db()}})
    flash('Oferta creada.', 'success')
    return redirect(url_for('ofertas.lista'))


# ---------- EDITAR ----------
@ofertas_bp.route('/<modelo_id>/<codigo>/edit', methods=['GET', 'POST'])
def editar(modelo_id, codigo):
    auto, actual = buscar_oferta(modelo_id, codigo)

    if request.method == 'GET':
        form = dict(actual,
                    fecha_inicio=actual['fecha_inicio'].strftime('%Y-%m-%d') if actual.get('fecha_inicio') else '',
                    fecha_fin=actual['fecha_fin'].strftime('%Y-%m-%d') if actual.get('fecha_fin') else '',
                    activo='on' if actual.get('activo') else '')
        return mostrar_formulario(form, auto)

    oferta, errores = Oferta.desde_formulario(request.form, auto['precio_base'])
    if oferta and oferta.codigo != codigo and any(d.get('codigo') == oferta.codigo for d in auto['descuentos']):
        errores.append('Ese modelo ya tiene otra oferta con ese código.')
    if errores:
        for e in errores:
            flash(e, 'danger')
        return mostrar_formulario(request.form, auto)

    # Operador posicional $: reemplaza solo el elemento del array que tiene ese código
    modelos().update_one({'_id': auto['_id'], 'descuentos.codigo': codigo},
                         {'$set': {'descuentos.$': oferta.to_db()}})
    flash('Oferta actualizada.', 'success')
    return redirect(url_for('ofertas.lista'))


# ---------- ELIMINAR ----------
@ofertas_bp.route('/<modelo_id>/<codigo>/delete', methods=['GET', 'POST'])
def eliminar(modelo_id, codigo):
    auto, oferta = buscar_oferta(modelo_id, codigo)

    if request.method == 'POST':
        # $pull quita del array el elemento que cumple la condición
        modelos().update_one({'_id': auto['_id']}, {'$pull': {'descuentos': {'codigo': codigo}}})
        flash('Oferta eliminada.', 'success')
        return redirect(url_for('ofertas.lista'))

    return render_template('ofertas/eliminar.html', auto=auto, oferta=oferta, tipos=TIPOS)
