from flask import Blueprint, flash, redirect, render_template, url_for

import consultas
from routes import get_db, revisar_conexion

reportes_bp = Blueprint("reportes", __name__, url_prefix="/reportes")
reportes_bp.before_request(revisar_conexion)


def _comparar_grafico(
    datos_actuales,
    datos_anteriores,
    campo_etiqueta,
    campos_valor
):
    """Empareja filas actuales y anteriores, incluidas las que desaparecieron."""
    datos_anteriores_por_nombre = {
        dato[campo_etiqueta]: dato
        for dato in datos_anteriores
    }
    datos_actuales_por_nombre = {
        dato[campo_etiqueta]: dato
        for dato in datos_actuales
    }
    etiquetas = list(datos_actuales_por_nombre)
    etiquetas.extend(
        etiqueta
        for etiqueta in datos_anteriores_por_nombre
        if etiqueta not in datos_actuales_por_nombre
    )

    comparaciones = []
    for etiqueta in etiquetas:
        dato_actual = datos_actuales_por_nombre.get(etiqueta, {})
        dato_anterior = datos_anteriores_por_nombre.get(etiqueta, {})
        comparaciones.append({
            "etiqueta": etiqueta,
            "actual": {
                campo: dato_actual.get(campo)
                for campo in campos_valor
            },
            "anterior": {
                campo: dato_anterior.get(campo)
                for campo in campos_valor
            },
        })

    return comparaciones


def _preparar_datos_vista(db):
    """Prepara el reporte en vivo, el último snapshot y las comparaciones."""
    coleccion_reportes = db["reportes"]
    ultimo_reporte = coleccion_reportes.find_one(
        {},
        sort=[("fecha_creacion", -1)]
    )
    reporte_actual = consultas.construir_reporte(
        db,
        reporte_anterior=ultimo_reporte
    )

    graficos_actuales = {
        grafico["tipo"]: grafico["datos"]
        for grafico in reporte_actual["graficos"]
    }
    tipos_comparables = {
        "ventas_por_vendedor": ("vendedor", ("cantidad", "total_usd")),
        "ventas_por_mes": ("mes", ("cantidad", "total_usd")),
        "resumen_stock": (
            "auto_nombre",
            ("disponibles", "con_placa", "sin_placa")
        ),
    }
    comparaciones_graficos = {}

    for tipo_grafico, (campo_etiqueta, campos_valor) in tipos_comparables.items():
        comparaciones_graficos[tipo_grafico] = _comparar_grafico(
            graficos_actuales.get(tipo_grafico, []),
            consultas.obtener_datos_grafico(ultimo_reporte, tipo_grafico),
            campo_etiqueta,
            campos_valor
        )

    nombres_kpis = (
        ("ventas", "Ventas", "cantidad"),
        ("total_vendido", "Total vendido", "moneda"),
        ("unidades_en_stock", "Unidades en stock", "cantidad"),
        ("saldo_por_cobrar", "Saldo por cobrar (plazos)", "moneda"),
        ("reclamos_abiertos", "Reclamos abiertos", "cantidad"),
    )
    comparaciones_kpis = []

    for clave, etiqueta, formato in nombres_kpis:
        valor_actual = reporte_actual[clave]
        valor_anterior = (
            ultimo_reporte.get(clave)
            if ultimo_reporte
            else None
        )
        comparaciones_kpis.append({
            "clave": clave,
            "etiqueta": etiqueta,
            "formato": formato,
            "actual": valor_actual,
            "anterior": valor_anterior,
            "diferencia": (
                round(valor_actual - valor_anterior, 2)
                if valor_anterior is not None
                else None
            ),
        })

    historial_reportes = list(
        coleccion_reportes.find(
            {},
            {
                "fecha_creacion": 1,
                "ventas": 1,
                "total_vendido": 1,
                "unidades_en_stock": 1,
                "saldo_por_cobrar": 1,
                "reclamos_abiertos": 1,
            }
        ).sort("fecha_creacion", -1).limit(10)
    )

    return {
        "reporte_actual": reporte_actual,
        "ultimo_reporte": ultimo_reporte,
        "categorias_actuales": graficos_actuales.get("ventas_por_categoria", []),
        "ranking_modelos_actual": graficos_actuales.get("ranking_modelos", []),
        # HU-03: descuentos por mes y oferta más usada
        "descuentos_por_mes_actual": graficos_actuales.get("descuentos_por_mes", []),
        "oferta_mas_usada": reporte_actual.get("oferta_mas_usada"),
        "comparaciones_kpis": comparaciones_kpis,
        "comparaciones_graficos": comparaciones_graficos,
        "historial_reportes": historial_reportes,
    }


@reportes_bp.route("/", methods=["GET"], strict_slashes=False)
def inicio():
    return render_template(
        "reportes.html",
        **_preparar_datos_vista(get_db())
    )


@reportes_bp.route("/actualizar", methods=["POST"])
def actualizar():
    flash("Los datos del reporte se actualizaron.", "success")
    return redirect(url_for("reportes.inicio"))


@reportes_bp.route("/guardar", methods=["POST"])
def guardar():
    consultas.guardar_reporte(get_db())
    flash("El reporte se guardó correctamente.", "success")
    return redirect(url_for("reportes.inicio"))
