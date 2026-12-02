from flask import Blueprint

# Blueprint de ventas: sus rutas se agregan en las siguientes fases
ventas_bp = Blueprint('ventas', __name__, url_prefix='/ventas')
