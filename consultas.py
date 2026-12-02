def auto_mas_vendido(db) -> list[dict]:
    """
    Top 5 modelos más vendidos.
    Retorna: [{auto_nombre, total_vendidos}]
    """
    pipeline = [
        # $match: Filtra solo las ventas válidas (descarta ventas canceladas)
        {
            "$match": {
                "estado_venta": {"$ne": "cancelada"}
            }
        },
        # $unwind: Descompone el array embebido 'unidades_vendidas' para procesar cada auto individualmente
        {
            "$unwind": "$unidades_vendidas"
        },
        # $group: Agrupa por marca y modelo concatenados, sumando 1 por cada unidad vendida
        {
            "$group": {
                "_id": {
                    "$concat": ["$unidades_vendidas.marca", " ", "$unidades_vendidas.modelo"]
                },
                "total_vendidos": {"$sum": 1}
            }
        },
        # $sort: Ordena de mayor a menor cantidad de unidades vendidas
        {
            "$sort": {"total_vendidos": -1}
        },
        # $limit: Conserva únicamente los primeros 5 resultados (Top 5)
        {
            "$limit": 5
        },
        # $project: Renombra '_id' a 'auto_nombre' y oculta el campo '_id' original
        {
            "$project": {
                "_id": 0,
                "auto_nombre": "$_id",
                "total_vendidos": 1
            }
        }
    ]
    return list(db["ventas"].aggregate(pipeline))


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