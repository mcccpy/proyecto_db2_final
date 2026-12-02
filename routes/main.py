from flask import Blueprint, render_template, current_app

from models.auto import preparar_para_vista

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def inicio():
    db = current_app.config['DB']
    conectado = db is not None
    autos = []
    if conectado:
        # Últimos 6 autos registrados (el _id de MongoDB guarda la fecha de creación)
        autos = [preparar_para_vista(a) for a in db['modelos_autos'].find().sort('_id', -1).limit(6)]
    # Las ofertas se llenan en la fase de ofertas
    return render_template('index.html', conectado=conectado, autos=autos, ofertas=[])
