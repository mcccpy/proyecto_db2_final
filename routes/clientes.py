from flask import Blueprint

# Blueprint de clientes: sus rutas se agregan en las siguientes fases
clientes_bp = Blueprint('clientes', __name__, url_prefix='/clientes')
