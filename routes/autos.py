import os
import re
import uuid

from bson import ObjectId
from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash, current_app, abort)
from werkzeug.utils import secure_filename

from models.auto import Auto, CATEGORIAS, preparar_para_vista

autos_bp = Blueprint('autos', __name__, url_prefix='/autos')

EXTENSIONES_PERMITIDAS = {'jpg', 'jpeg', 'png', 'webp'}


def coleccion():
    """Colección de MongoDB donde están los autos."""
    return current_app.config['DB']['modelos_autos']


@autos_bp.before_request
def revisar_conexion():
    """Antes de cualquier ruta de autos: si no hay base de datos, volvemos al inicio con un aviso."""
    if current_app.config['DB'] is None:
        flash('Sin conexión a la base de datos. Revisa el acceso a MongoDB Atlas.', 'danger')
        return redirect('/')


def buscar_auto(id):
    """Busca un auto por su _id. Si el id no es válido o no existe → página 404."""
    if not ObjectId.is_valid(id):
        abort(404)
    auto = coleccion().find_one({'_id': ObjectId(id)})
    if auto is None:
        abort(404)
    return auto


def guardar_imagen(errores):
    """Devuelve la imagen elegida: el archivo subido (se guarda en static/uploads)
    o, si no se subió archivo, la URL escrita. Puede devolver '' si no hay imagen."""
    archivo = request.files.get('imagen_archivo')
    if archivo and archivo.filename:
        extension = archivo.filename.rsplit('.', 1)[-1].lower()
        if '.' not in archivo.filename or extension not in EXTENSIONES_PERMITIDAS:
            errores.append('La imagen debe ser jpg, jpeg, png o webp.')
            return ''
        if errores:
            return ''  # si el formulario tiene errores no guardamos el archivo
        # Nombre seguro y único para no pisar archivos con el mismo nombre
        nombre = uuid.uuid4().hex[:8] + '_' + secure_filename(archivo.filename)
        archivo.save(os.path.join(current_app.config['UPLOAD_FOLDER'], nombre))
        return '/static/uploads/' + nombre
    return request.form.get('imagen_url', '').strip()


def borrar_imagenes_subidas(imagenes):
    """Borra del disco las imágenes que se subieron a static/uploads (las URL externas no)."""
    for ruta in imagenes:
        if ruta.startswith('/static/uploads/'):
            archivo = os.path.join(current_app.config['UPLOAD_FOLDER'], ruta.split('/')[-1])
            if os.path.exists(archivo):
                os.remove(archivo)


# ---------- LISTA ----------
@autos_bp.route('/', strict_slashes=False)  # responde en /autos y /autos/
def lista():
    # Leemos los filtros de la URL (querystring), ej: /autos?categoria=SUV&q=toyota&precio_min=20000
    filtros = {
        'categoria': request.args.get('categoria', '').strip(),
        'q': request.args.get('q', '').strip(),
        'precio_min': request.args.get('precio_min', '').strip(),
        'precio_max': request.args.get('precio_max', '').strip(),
    }

    # Armamos la consulta de MongoDB. Cada filtro elegido se suma a la consulta (se combinan con AND).
    consulta = {}

    if filtros['categoria'] in CATEGORIAS:
        consulta['categoria'] = filtros['categoria']

    if filtros['q']:
        # Texto en marca O modelo; $options 'i' = sin distinguir mayúsculas.
        # re.escape evita que caracteres como "." o "+" se tomen como parte de la expresión regular.
        texto = {'$regex': re.escape(filtros['q']), '$options': 'i'}
        consulta['$or'] = [{'marca': texto}, {'modelo': texto}]

    # Rango de precio: $gte = mayor o igual, $lte = menor o igual
    rango = {}
    for campo, operador in (('precio_min', '$gte'), ('precio_max', '$lte')):
        if filtros[campo]:
            try:
                rango[operador] = float(filtros[campo])
            except ValueError:
                flash(f'El precio {"mínimo" if campo == "precio_min" else "máximo"} debe ser un número.', 'warning')
    if rango:
        consulta['precio_base'] = rango

    autos = [preparar_para_vista(a) for a in coleccion().find(consulta).sort('marca', 1)]
    hay_filtros = any(filtros.values())
    return render_template('autos/lista.html', autos=autos, filtros=filtros,
                           categorias=CATEGORIAS, hay_filtros=hay_filtros)


# ---------- NUEVO ----------
@autos_bp.route('/new', methods=['GET', 'POST'])
def nuevo():
    if request.method == 'POST':
        auto, errores = Auto.desde_formulario(request.form)
        imagen = guardar_imagen(errores)
        if errores:
            for e in errores:
                flash(e, 'danger')
            # Volvemos a mostrar el formulario con lo que escribió el usuario
            return render_template('autos/form.html', auto=request.form, categorias=CATEGORIAS, editar=False)

        auto.imagenes_url = [imagen] if imagen else []
        documento = auto.to_db()
        documento['descuentos'] = []   # las ofertas se agregan en otra fase
        documento['unidades'] = []     # las unidades se agregan como lote en otra fase
        resultado = coleccion().insert_one(documento)
        flash('Auto registrado correctamente.', 'success')
        return redirect(url_for('autos.detalle', id=resultado.inserted_id))

    return render_template('autos/form.html', auto={}, categorias=CATEGORIAS, editar=False)


# ---------- DETALLE ----------
@autos_bp.route('/<id>')
def detalle(id):
    auto = preparar_para_vista(buscar_auto(id))
    return render_template('autos/detalle.html', auto=auto)


# ---------- EDITAR ----------
@autos_bp.route('/<id>/edit', methods=['GET', 'POST'])
def editar(id):
    auto_actual = buscar_auto(id)

    if request.method == 'POST':
        auto, errores = Auto.desde_formulario(request.form)
        imagen = guardar_imagen(errores)
        if errores:
            for e in errores:
                flash(e, 'danger')
            datos = dict(request.form, _id=auto_actual['_id'])
            return render_template('autos/form.html', auto=datos, categorias=CATEGORIAS, editar=True)

        # La imagen principal es la primera; las demás se conservan
        otras = (auto_actual.get('imagenes_url') or [])[1:]
        auto.imagenes_url = ([imagen] if imagen else []) + otras

        # $set solo cambia los campos del formulario: unidades y descuentos no se tocan
        coleccion().update_one({'_id': auto_actual['_id']}, {'$set': auto.to_db()})
        flash('Auto actualizado correctamente.', 'success')
        return redirect(url_for('autos.detalle', id=id))

    # GET: llenamos el formulario con los datos guardados
    specs = auto_actual.get('especificaciones_generales') or {}
    imagenes = auto_actual.get('imagenes_url') or []
    datos = {**auto_actual, **specs, 'imagen_url': imagenes[0] if imagenes else ''}
    return render_template('autos/form.html', auto=datos, categorias=CATEGORIAS, editar=True)


# ---------- ELIMINAR ----------
@autos_bp.route('/<id>/delete', methods=['GET', 'POST'])
def eliminar(id):
    auto = buscar_auto(id)

    if request.method == 'POST':
        coleccion().delete_one({'_id': auto['_id']})
        borrar_imagenes_subidas(auto.get('imagenes_url') or [])
        flash('Auto eliminado.', 'success')
        return redirect(url_for('autos.lista'))

    # GET: pantalla de confirmación
    return render_template('autos/eliminar.html', auto=preparar_para_vista(auto))
