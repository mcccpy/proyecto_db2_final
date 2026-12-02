from flask import Blueprint, render_template

import consultas   # funciones de agregación escritas por Mateo (cada una recibe db y devuelve una lista de dicts)
from routes import get_db, revisar_conexion

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')
dashboard_bp.before_request(revisar_conexion)


@dashboard_bp.route('/', strict_slashes=False)
def inicio():
    db = get_db()
    datos = {
        'top_autos': consultas.auto_mas_vendido(db),              # R8
        'por_vendedor': consultas.ventas_por_vendedor(db),        # R12
        'por_mes': consultas.ventas_por_mes(db),                  # R9
        'stock': consultas.resumen_stock(db),                     # R9
        'consultas': consultas.resumen_consultas(db),             # R9
        'plazos': consultas.ventas_a_plazos_pendientes(db),       # R13
    }

    # Indicadores generales (se calculan con los mismos resultados, sin otra consulta)
    resumen = {
        'ventas': sum(m['cantidad'] for m in datos['por_mes']),
        'total_usd': sum(m['total_usd'] for m in datos['por_mes']),
        'disponibles': sum(s['disponibles'] for s in datos['stock']),
        'reclamos_abiertos': sum(c['cantidad'] for c in datos['consultas']
                                 if c['tipo'] == 'reclamo' and c['estado'] == 'Abierto'),
        'saldo_plazos': sum(p['saldo_usd'] for p in datos['plazos']),
    }

    # Máximos para dibujar las barras proporcionales (evitamos dividir por 0)
    maximos = {
        'top_autos': max([a['total_vendidos'] for a in datos['top_autos']] or [1]),
        'por_vendedor': max([v['total_usd'] for v in datos['por_vendedor']] or [1]),
        'por_mes': max([m['total_usd'] for m in datos['por_mes']] or [1]),
    }
    return render_template('dashboard.html', resumen=resumen, maximos=maximos, **datos)
