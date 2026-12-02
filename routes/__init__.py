"""Funciones de ayuda que usan todos los Blueprints."""
from bson import ObjectId
from flask import current_app, flash, redirect, abort


def get_db():
    """Base de datos guardada al arrancar la app (None si no hubo conexión)."""
    return current_app.config['DB']


def revisar_conexion():
    """Se ejecuta antes de cada ruta (before_request): si no hay base de datos,
    volvemos al inicio con un aviso en vez de mostrar un error."""
    if get_db() is None:
        flash('Sin conexión a la base de datos. Revisa el acceso a MongoDB Atlas.', 'danger')
        return redirect('/')


def buscar_por_id(nombre_coleccion, id):
    """Busca un documento por su _id. Si el id no es un ObjectId válido o no existe → 404."""
    if not ObjectId.is_valid(id):
        abort(404)
    documento = get_db()[nombre_coleccion].find_one({'_id': ObjectId(id)})
    if documento is None:
        abort(404)
    return documento
