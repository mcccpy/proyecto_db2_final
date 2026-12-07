from flask import Blueprint, render_template, current_app

from models.auto import preparar_para_vista

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def inicio():
    db = current_app.config['DB']
    conectado = db is not None
    autos = []
    ofertas = []
    if conectado:
        # Últimos 6 autos registrados (el _id de MongoDB guarda la fecha de creación)
        autos = [preparar_para_vista(a) for a in db['modelos_autos'].find().sort('_id', -1).limit(6)]

        # Ofertas vigentes: modelos que tienen algún descuento y que hoy lo aplican
        for a in db['modelos_autos'].find({'descuentos.activo': True}):
            a = preparar_para_vista(a)
            if a['oferta']:
                ofertas.append({
                    'titulo': a['oferta']['descripcion'],
                    'auto_nombre': a['nombre'],
                    'descuento_pct': a['descuento_pct'],
                    'auto_id': a['_id'],
                    'precio_base': a['precio_base'],
                    'precio_final': a['precio_final'],
                    'auto': a,   # el auto completo, para dibujar su tarjeta
                })
    return render_template('index.html', conectado=conectado, autos=autos, ofertas=ofertas)


@main_bp.route('/reportes')
def reportes():
    # Datos simulados para maquetar la vista; no se consultan colecciones.
    datos_reportes = {
        'total_generado': 485000,
        'ventas_por_categoria': [
            {'categoria': 'SUV', 'monto_generado': 210000, 'cantidad_vendida': 7},
            {'categoria': 'Camioneta', 'monto_generado': 150000, 'cantidad_vendida': 4},
            {'categoria': 'Sedán', 'monto_generado': 90000, 'cantidad_vendida': 5},
            {'categoria': 'Compacto', 'monto_generado': 35000, 'cantidad_vendida': 2},
        ],
    }
    return render_template('reportes.html', datos_reportes=datos_reportes)
