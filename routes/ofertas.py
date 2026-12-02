from flask import Blueprint

# Blueprint de ofertas: sus rutas se agregan en las siguientes fases
ofertas_bp = Blueprint('ofertas', __name__, url_prefix='/ofertas')
