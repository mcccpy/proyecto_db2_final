from datetime import datetime, timezone


def ranking_modelos_completo(db) -> list[dict]:
    """Devuelve todos los modelos vendidos, ordenados por unidades y monto."""
    pipeline = [
        {"$match": {"estado_venta": {"$ne": "cancelada"}}},
        {"$unwind": "$unidades_vendidas"},
        {
            "$group": {
                "_id": {
                    "$concat": ["$unidades_vendidas.marca", " ", "$unidades_vendidas.modelo"]
                },
                "total_vendidos": {"$sum": 1},
                "total_usd": {
                    "$sum": {
                        "$ifNull": [
                            "$unidades_vendidas.precio_final_unidad",
                            "$unidades_vendidas.precio_lista"
                        ]
                    }
                }
            }
        },
        {"$sort": {"total_vendidos": -1, "total_usd": -1, "_id": 1}},
        {
            "$project": {
                "_id": 0,
                "auto_nombre": "$_id",
                "total_vendidos": 1,
                "total_usd": {"$round": ["$total_usd", 2]}
            }
        }
    ]
    return list(db["ventas"].aggregate(pipeline))


def auto_mas_vendido(db) -> list[dict]:
    """Mantiene el Top 5 usado por el Dashboard."""
    return ranking_modelos_completo(db)[:5]


def ventas_por_categoria(db) -> list[dict]:
    """Agrupa unidades vendidas por categoría, unidades y monto total."""
    pipeline = [
        {"$match": {"estado_venta": {"$ne": "cancelada"}}},
        {"$unwind": "$unidades_vendidas"},
        {
            "$lookup": {
                "from": "modelos_autos",
                "localField": "unidades_vendidas.modelo_id",
                "foreignField": "_id",
                "as": "modelo_actual"
            }
        },
        {
            "$addFields": {
                "categoria_venta": {
                    "$ifNull": [
                        {"$arrayElemAt": ["$modelo_actual.categoria", 0]},
                        "Sin categoría"
                    ]
                }
            }
        },
        {
            "$group": {
                "_id": "$categoria_venta",
                "cantidad_vendidos": {"$sum": 1},
                "total_usd": {
                    "$sum": {
                        "$ifNull": [
                            "$unidades_vendidas.precio_final_unidad",
                            "$unidades_vendidas.precio_lista"
                        ]
                    }
                }
            }
        },
        {"$sort": {"total_usd": -1, "_id": 1}},
        {
            "$project": {
                "_id": 0,
                "categoria": "$_id",
                "cantidad_vendidos": 1,
                "total_usd": {"$round": ["$total_usd", 2]}
            }
        }
    ]
    return list(db["ventas"].aggregate(pipeline))


def obtener_kpis_dashboard(
    db,
    ventas_por_mes_actual=None,
    resumen_stock_actual=None
) -> dict:
    """Consolida los cinco indicadores mostrados en el Dashboard."""
    ventas_por_mes_actual = (
        ventas_por_mes_actual
        if ventas_por_mes_actual is not None
        else ventas_por_mes(db)
    )
    resumen_stock_actual = (
        resumen_stock_actual
        if resumen_stock_actual is not None
        else resumen_stock(db)
    )
    plazos_pendientes = ventas_a_plazos_pendientes(db)
    resumen_consultas_actual = resumen_consultas(db)

    return {
        "ventas": sum(mes["cantidad"] for mes in ventas_por_mes_actual),
        "total_vendido": round(
            sum(mes["total_usd"] for mes in ventas_por_mes_actual),
            2
        ),
        "unidades_en_stock": sum(
            modelo["disponibles"] for modelo in resumen_stock_actual
        ),
        "saldo_por_cobrar": round(
            sum(venta["saldo_usd"] for venta in plazos_pendientes),
            2
        ),
        "reclamos_abiertos": sum(
            consulta["cantidad"]
            for consulta in resumen_consultas_actual
            if consulta["tipo"] == "reclamo" and consulta["estado"] == "Abierto"
        ),
    }


def _agregar_puestos(datos_actuales, datos_anteriores, campo_nombre):
    """Añade puestos base uno y los puestos equivalentes del snapshot anterior."""
    puestos_anteriores = {
        dato[campo_nombre]: dato["puesto_actual"]
        for dato in datos_anteriores
    }

    for puesto, dato_actual in enumerate(datos_actuales, start=1):
        dato_actual["puesto_actual"] = puesto
        dato_actual["puesto_anterior"] = puestos_anteriores.get(
            dato_actual[campo_nombre]
        )

    return datos_actuales


def obtener_datos_grafico(reporte, tipo_grafico):
    """Busca los datos de un gráfico en un snapshot, o devuelve una lista vacía."""
    if not reporte:
        return []

    for grafico in reporte.get("graficos", []):
        if grafico.get("tipo") == tipo_grafico:
            return grafico.get("datos", [])

    return []


def construir_reporte(db, reporte_anterior=None, fecha_creacion=None) -> dict:
    """Construye métricas actuales y los gráficos normalizados del reporte."""
    categorias = ventas_por_categoria(db)
    ranking_modelos = ranking_modelos_completo(db)
    datos_por_vendedor = ventas_por_vendedor(db)
    datos_por_mes = ventas_por_mes(db)
    datos_stock = resumen_stock(db)
    # HU-03: descuentos por mes y oferta más usada (quedan guardados en el snapshot)
    datos_descuentos = descuentos_por_mes(db)
    oferta_top = oferta_mas_usada(db)

    categorias = _agregar_puestos(
        categorias,
        obtener_datos_grafico(reporte_anterior, "ventas_por_categoria"),
        "categoria"
    )
    ranking_modelos = _agregar_puestos(
        ranking_modelos,
        obtener_datos_grafico(reporte_anterior, "ranking_modelos"),
        "auto_nombre"
    )

    return {
        "fecha_creacion": fecha_creacion or datetime.now(timezone.utc),
        **obtener_kpis_dashboard(
            db,
            ventas_por_mes_actual=datos_por_mes,
            resumen_stock_actual=datos_stock
        ),
        "oferta_mas_usada": oferta_top,
        "graficos": [
            {"tipo": "ventas_por_categoria", "datos": categorias},
            {"tipo": "ranking_modelos", "datos": ranking_modelos},
            {"tipo": "ventas_por_vendedor", "datos": datos_por_vendedor},
            {"tipo": "ventas_por_mes", "datos": datos_por_mes},
            {"tipo": "resumen_stock", "datos": datos_stock},
            {"tipo": "descuentos_por_mes", "datos": datos_descuentos},
        ],
    }


def guardar_reporte(db, report_id=None, fecha_creacion=None) -> dict:
    """Guarda un snapshot nuevo o reemplaza uno cuando se recibe su identificador."""
    coleccion_reportes = db["reportes"]
    filtro_reporte_anterior = (
        {"_id": {"$ne": report_id}}
        if report_id is not None
        else {}
    )
    reporte_anterior = coleccion_reportes.find_one(
        filtro_reporte_anterior,
        sort=[("fecha_creacion", -1)]
    )
    nuevo_reporte = construir_reporte(
        db,
        reporte_anterior=reporte_anterior,
        fecha_creacion=fecha_creacion
    )

    if report_id is None:
        resultado = coleccion_reportes.insert_one(nuevo_reporte)
        nuevo_reporte["_id"] = resultado.inserted_id
    else:
        nuevo_reporte["_id"] = report_id
        coleccion_reportes.replace_one(
            {"_id": report_id},
            nuevo_reporte,
            upsert=True
        )

    return nuevo_reporte


def ventas_por_vendedor(db) -> list[dict]:
    """
    Resumen de ventas y monto recaudado por cada vendedor.
    Retorna: [{vendedor, cantidad, total_usd}]
    """
    pipeline = [
        # $match: Excluye las ventas canceladas para no inflar las métricas comerciales
        {
            "$match": {
                "estado_venta": {"$ne": "cancelada"}
            }
        },
        # $group: Agrupa por el nombre embebido del vendedor, contando ventas y sumando el total pagado
        {
            "$group": {
                "_id": "$vendedor.nombre",
                "cantidad": {"$sum": 1},
                "total_usd": {"$sum": "$pago.total_pagado"}
            }
        },
        # $sort: Ordena por el mayor monto total vendido en dólares
        {
            "$sort": {"total_usd": -1}
        },
        # $project: Formatea las claves de salida y redondea 'total_usd' a 2 decimales
        {
            "$project": {
                "_id": 0,
                "vendedor": "$_id",
                "cantidad": 1,
                "total_usd": {"$round": ["$total_usd", 2]}
            }
        }
    ]
    return list(db["ventas"].aggregate(pipeline))


def ventas_por_mes(db) -> list[dict]:
    """
    Evolución mensual de ventas.
    Retorna: [{mes: "2026-11", cantidad, total_usd}]
    """
    pipeline = [
        # $match: Filtra ventas activas (completadas o pendientes de pago)
        {
            "$match": {
                "estado_venta": {"$ne": "cancelada"}
            }
        },
        # $group: Extrae el año y mes de 'fecha_venta' en formato "YYYY-MM" para agrupar por periodo
        {
            "$group": {
                "_id": {
                    "$dateToString": {"format": "%Y-%m", "date": "$fecha_venta"}
                },
                "cantidad": {"$sum": 1},
                "total_usd": {"$sum": "$pago.total_pagado"}
            }
        },
        # $sort: Ordena cronológicamente de mes más antiguo a más reciente
        {
            "$sort": {"_id": 1}
        },
        # $project: Mapea '_id' a 'mes' y redondea el monto total
        {
            "$project": {
                "_id": 0,
                "mes": "$_id",
                "cantidad": 1,
                "total_usd": {"$round": ["$total_usd", 2]}
            }
        }
    ]
    return list(db["ventas"].aggregate(pipeline))


def descuentos_por_mes(db) -> list[dict]:
    """
    HU-03: Dinero descontado con ofertas en cada mes.
    Retorna: [{mes: "2026-11", total_descontado, ventas_con_descuento}]
    """
    pipeline = [
        # $match: Ignora las ventas canceladas (igual que el resto de reportes)
        {
            "$match": {
                "estado_venta": {"$ne": "cancelada"}
            }
        },
        # $group: Agrupa por mes de 'fecha_venta' ("YYYY-MM"), suma los descuentos
        # y cuenta solo las ventas cuyo descuento es mayor a 0
        {
            "$group": {
                "_id": {
                    "$dateToString": {"format": "%Y-%m", "date": "$fecha_venta"}
                },
                # $ifNull: si una venta no tuviera el campo, se cuenta como 0
                "total_descontado": {
                    "$sum": {"$ifNull": ["$pago.total_descuentos", 0]}
                },
                # $cond: suma 1 si la venta tuvo descuento, 0 si no
                "ventas_con_descuento": {
                    "$sum": {
                        "$cond": [{"$gt": ["$pago.total_descuentos", 0]}, 1, 0]
                    }
                }
            }
        },
        # $sort: Ordena del mes más antiguo al más reciente
        {
            "$sort": {"_id": 1}
        },
        # $project: Renombra '_id' a 'mes' y redondea el total a 2 decimales
        {
            "$project": {
                "_id": 0,
                "mes": "$_id",
                "total_descontado": {"$round": ["$total_descontado", 2]},
                "ventas_con_descuento": 1
            }
        }
    ]
    return list(db["ventas"].aggregate(pipeline))


def oferta_mas_usada(db) -> dict | None:
    """
    HU-03: Código de oferta aplicado a más unidades vendidas.
    Retorna: {codigo, veces_usada, total_descontado} o None si no hay ofertas usadas.
    """
    pipeline = [
        # $match: Ignora las ventas canceladas
        {
            "$match": {
                "estado_venta": {"$ne": "cancelada"}
            }
        },
        # $unwind: Separa cada unidad vendida en su propio documento,
        # porque el descuento se aplica por unidad
        {
            "$unwind": "$unidades_vendidas"
        },
        # $match: Se queda solo con las unidades que tienen una oferta aplicada
        # (descuento_aplicado es null cuando no hubo oferta)
        {
            "$match": {
                "unidades_vendidas.descuento_aplicado": {"$ne": None}
            }
        },
        # $group: Agrupa por código de oferta, cuenta usos y suma lo descontado
        {
            "$group": {
                "_id": "$unidades_vendidas.descuento_aplicado.codigo",
                "veces_usada": {"$sum": 1},
                "total_descontado": {
                    "$sum": "$unidades_vendidas.descuento_aplicado.monto_descontado"
                }
            }
        },
        # $sort: La más usada primero; si empatan, la que más descontó
        {
            "$sort": {"veces_usada": -1, "total_descontado": -1, "_id": 1}
        },
        # $limit: Solo interesa la primera (la más usada)
        {
            "$limit": 1
        },
        # $project: Renombra '_id' a 'codigo' y redondea el total
        {
            "$project": {
                "_id": 0,
                "codigo": "$_id",
                "veces_usada": 1,
                "total_descontado": {"$round": ["$total_descontado", 2]}
            }
        }
    ]
    resultado = list(db["ventas"].aggregate(pipeline))
    # Si ninguna venta usó ofertas, devolvemos None para que la página no se rompa
    return resultado[0] if resultado else None


def resumen_stock(db) -> list[dict]:
    """
    Inventario actual por modelo desglosado en unidades disponibles, con placa y sin placa.
    Retorna: [{auto_nombre, categoria, disponibles, con_placa, sin_placa}]
    """
    pipeline = [
        # $unwind: Despliega la lista embebida 'unidades' manteniendo modelos incluso si tuvieran 0 unidades
        {
            "$unwind": {
                "path": "$unidades",
                "preserveNullAndEmptyArrays": True
            }
        },
        # $group: Agrupa por modelo y evalúa condicionalmente cada unidad disponible
        {
            "$group": {
                "_id": {
                    "auto_nombre": {"$concat": ["$marca", " ", "$modelo"]},
                    "categoria": "$categoria"
                },
                # Suma 1 solo si el estado de la unidad es 'disponible'
                "disponibles": {
                    "$sum": {
                        "$cond": [{"$eq": ["$unidades.estado", "disponible"]}, 1, 0]
                    }
                },
                # Suma 1 si está disponible Y su campo 'placa' no es null
                "con_placa": {
                    "$sum": {
                        "$cond": [
                            {
                                "$and": [
                                    {"$eq": ["$unidades.estado", "disponible"]},
                                    {"$ne": ["$unidades.placa", None]}
                                ]
                            },
                            1,
                            0
                        ]
                    }
                },
                # Suma 1 si está disponible Y su campo 'placa' es null
                "sin_placa": {
                    "$sum": {
                        "$cond": [
                            {
                                "$and": [
                                    {"$eq": ["$unidades.estado", "disponible"]},
                                    {"$eq": ["$unidades.placa", None]}
                                ]
                            },
                            1,
                            0
                        ]
                    }
                }
            }
        },
        # $sort: Ordena alfabéticamente por nombre de auto
        {
            "$sort": {"_id.auto_nombre": 1}
        },
        # $project: Aplana la estructura del diccionario '_id' al formato plano solicitado
        {
            "$project": {
                "_id": 0,
                "auto_nombre": "$_id.auto_nombre",
                "categoria": "$_id.categoria",
                "disponibles": 1,
                "con_placa": 1,
                "sin_placa": 1
            }
        }
    ]
    return list(db["modelos_autos"].aggregate(pipeline))


def resumen_consultas(db) -> list[dict]:
    """
    Conteo de tickets agrupados por tipo ('consulta'/'reclamo') y estado ('Abierto'/'Cerrado').
    Retorna: [{tipo, estado, cantidad}]
    """
    pipeline = [
        # $group: Agrupa por combinación única de 'tipo' y 'estado'
        {
            "$group": {
                "_id": {
                    "tipo": "$tipo",
                    "estado": "$estado"
                },
                "cantidad": {"$sum": 1}
            }
        },
        # $sort: Ordena primero por tipo y luego por estado
        {
            "$sort": {"_id.tipo": 1, "_id.estado": 1}
        },
        # $project: Extrae los campos de '_id' al nivel raíz del diccionario
        {
            "$project": {
                "_id": 0,
                "tipo": "$_id.tipo",
                "estado": "$_id.estado",
                "cantidad": 1
            }
        }
    ]
    return list(db["consultas"].aggregate(pipeline))


def ventas_a_plazos_pendientes(db) -> list[dict]:
    """
    Ventas financiadas que aún tienen cuotas por pagar.
    Retorna: [{_id, cliente_nombre, auto_nombre, cuotas, cuotas_pagadas, saldo_usd}]
    """
    pipeline = [
        # $match: Filtra ventas con financiamiento activo donde las cuotas pagadas sean menores al total de cuotas
        {
            "$match": {
                "pago.metodo": "financiamiento",
                "estado_venta": {"$ne": "cancelada"},
                "$expr": {
                    "$lt": ["$pago.plazos.cuotas_pagadas", "$pago.plazos.cuotas"]
                }
            }
        },
        # $project: Extrae datos del cliente, el primer vehículo vendido y calcula el saldo restante en USD
        {
            "$project": {
                "_id": 1,
                "cliente_nombre": "$cliente.nombre",
                "auto_nombre": {
                    "$let": {
                        "vars": {"primera_unidad": {"$arrayElemAt": ["$unidades_vendidas", 0]}},
                        "in": {"$concat": ["$$primera_unidad.marca", " ", "$$primera_unidad.modelo"]}
                    }
                },
                "cuotas": "$pago.plazos.cuotas",
                "cuotas_pagadas": "$pago.plazos.cuotas_pagadas",
                "saldo_usd": {
                    "$round": [
                        {
                            "$multiply": [
                                {"$subtract": ["$pago.plazos.cuotas", "$pago.plazos.cuotas_pagadas"]},
                                "$pago.plazos.monto_cuota"
                            ]
                        },
                        2
                    ]
                }
            }
        },
        # $sort: Ordena mostrando primero los clientes con mayor saldo pendiente
        {
            "$sort": {"saldo_usd": -1}
        }
    ]
    return list(db["ventas"].aggregate(pipeline))