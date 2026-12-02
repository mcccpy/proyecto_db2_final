from flask import Blueprint, render_template, request, redirect, url_for, flash

from models.usuario import Usuario, ROLES
from routes import get_db, revisar_conexion, buscar_por_id

# Clientes y vendedores viven en la misma colección "usuarios", separados por su rol
clientes_bp = Blueprint('clientes', __name__, url_prefix='/clientes')
clientes_bp.before_request(revisar_conexion)


@clientes_bp.route('/', strict_slashes=False)
def lista():
    usuarios = get_db()['usuarios']
    clientes = list(usuarios.find({'rol': 'comprador'}).sort('nombre', 1))
    vendedores = list(usuarios.find({'rol': 'vendedor'}).sort('nombre', 1))
    return render_template('clientes/lista.html', clientes=clientes, vendedores=vendedores)


@clientes_bp.route('/new', methods=['GET', 'POST'])
def nuevo():
    if request.method == 'POST':
        usuario, errores = Usuario.desde_formulario(request.form)
        if errores:
            for e in errores:
                flash(e, 'danger')
            return render_template('clientes/form.html', form=request.form, roles=ROLES)
        get_db()['usuarios'].insert_one(usuario.to_db())
        flash(f'{ROLES[usuario.rol]} registrado correctamente.', 'success')
        return redirect(url_for('clientes.lista'))

    # ?rol=vendedor permite abrir el formulario ya con el rol elegido
    return render_template('clientes/form.html', form={'rol': request.args.get('rol', 'comprador')}, roles=ROLES)


@clientes_bp.route('/<id>')
def detalle(id):
    usuario = buscar_por_id('usuarios', id)
    # Ventas donde participa: como cliente o como vendedor (campos de la referencia extendida)
    campo = 'vendedor.usuario_id' if usuario['rol'] == 'vendedor' else 'cliente.usuario_id'
    ventas = list(get_db()['ventas'].find({campo: usuario['_id']}).sort('fecha_venta', -1))
    return render_template('clientes/detalle.html', usuario=usuario, ventas=ventas, roles=ROLES)
