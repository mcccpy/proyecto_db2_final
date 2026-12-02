from flask import Blueprint

# Blueprint de autos: sus rutas se agregan en las siguientes fases
autos_bp = Blueprint('autos', __name__, url_prefix='/autos')
