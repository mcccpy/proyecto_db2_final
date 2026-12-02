from flask import Blueprint, render_template, current_app

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def inicio():
    db = current_app.config['DB']
    conectado = db is not None
    # Por ahora listas vacías; en las siguientes fases se llenan desde MongoDB
    return render_template('index.html', conectado=conectado, autos=[], ofertas=[])
