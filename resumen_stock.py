"""HU-04: resumen del stock para la página de inicio.

Una sola agregación sobre modelos_autos calcula tres números:
cuántos modelos hay, cuántas unidades están disponibles y cuántas se vendieron.
Como se calcula en cada visita al inicio, los números cambian solos
al ingresar un lote (llegan unidades "disponible") o al vender (una pasa a "vendido").
"""


def resumen_inventario(db):
    """Devuelve {'modelos': int, 'disponibles': int, 'vendidas': int}."""
    pipeline = [
        # 1) $project: solo necesitamos el array de unidades (y el _id, que viene siempre).
        #    Así MongoDB no arrastra imágenes, descripciones ni descuentos por el pipeline.
        {'$project': {'unidades': 1}},

        # 2) $unwind: separa el array embebido "unidades" en un documento por unidad.
        #    preserveNullAndEmptyArrays: True conserva los modelos SIN unidades
        #    (salen una vez, sin unidad), para que igual se cuenten como modelos.
        {'$unwind': {'path': '$unidades', 'preserveNullAndEmptyArrays': True}},

        # 3) $group con _id: None junta TODOS los documentos en un solo resultado:
        #    - modelos: $addToSet guarda cada _id de modelo una sola vez (sin repetir).
        #    - disponibles / vendidas: $sum suma 1 solo si el estado de la unidad coincide ($cond).
        {'$group': {
            '_id': None,
            'modelos': {'$addToSet': '$_id'},
            'disponibles': {'$sum': {'$cond': [{'$eq': ['$unidades.estado', 'disponible']}, 1, 0]}},
            'vendidas': {'$sum': {'$cond': [{'$eq': ['$unidades.estado', 'vendido']}, 1, 0]}},
        }},

        # 4) $project: $size convierte la lista de _id de modelos en un número y quitamos el _id.
        {'$project': {
            '_id': 0,
            'modelos': {'$size': '$modelos'},
            'disponibles': 1,
            'vendidas': 1,
        }},
    ]

    resultado = list(db['modelos_autos'].aggregate(pipeline))
    # Si la colección está vacía, la agregación no devuelve nada: mostramos ceros
    if not resultado:
        return {'modelos': 0, 'disponibles': 0, 'vendidas': 0}
    return resultado[0]
