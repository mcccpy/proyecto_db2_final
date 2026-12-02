from flask import Blueprint

# Blueprint de dashboard: sus rutas se agregan en las siguientes fases
dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')
