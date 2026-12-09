from flask import Blueprint, render_template, current_app

from models.auto import preparar_para_vista
from resumen_stock import resumen_inventario

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def inicio():
    db = current_app.config['DB']
    conectado = db is not None
    autos = []
    ofertas = []
    resumen = None   # HU-04: sin conexión no hay resumen y el inicio igual se muestra
    if conectado:
        # HU-04: modelos, unidades disponibles y vendidas (una agregación en resumen_stock.py)
        resumen = resumen_inventario(db)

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
    return render_template('index.html', conectado=conectado, autos=autos, ofertas=ofertas,
                           resumen=resumen)
