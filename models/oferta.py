"""Oferta: cada elemento del array "descuentos" embebido en un documento de modelos_autos.

No es una colección aparte: una oferta pertenece a un solo modelo y se lee junto con él.
Dentro de un modelo, cada oferta se identifica por su "codigo" (ej. BONO2026).
"""
import re
from datetime import datetime

from models.auto import a_numero

TIPOS = {'porcentaje': 'Porcentaje (%)', 'monto_fijo': 'Monto fijo (USD)'}


class Oferta:
    def __init__(self, codigo, descripcion, tipo, valor, fecha_inicio, fecha_fin, activo):
        self.codigo = codigo
        self.descripcion = descripcion
        self.tipo = tipo
        self.valor = valor
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.activo = activo

    def to_db(self):
        return {
            'codigo': self.codigo,
            'descripcion': self.descripcion,
            'tipo': self.tipo,
            'valor': self.valor,
            'fecha_inicio': self.fecha_inicio,
            'fecha_fin': self.fecha_fin,
            'activo': self.activo,
        }

    @staticmethod
    def desde_formulario(form, precio_base):
        """Lee y valida el formulario. Devuelve (oferta, errores)."""
        errores = []
        # El código va en la URL, por eso solo letras, números, - y _
        codigo = form.get('codigo', '').strip().upper()
        descripcion = form.get('descripcion', '').strip()
        tipo = form.get('tipo', '')
        valor = a_numero(form.get('valor'), float, 'Valor', errores, obligatorio=True)

        if not re.fullmatch(r'[A-Z0-9_-]{3,20}', codigo):
            errores.append('El código debe tener de 3 a 20 letras o números (sin espacios).')
        if not descripcion:
            errores.append('La descripción es obligatoria.')
        if tipo not in TIPOS:
            errores.append('Elige el tipo de descuento.')
        elif valor is not None:
            if tipo == 'porcentaje' and not (1 <= valor <= 90):
                errores.append('El porcentaje debe estar entre 1 y 90.')
            if tipo == 'monto_fijo' and not (0 < valor < precio_base):
                errores.append(f'El monto debe ser mayor que 0 y menor que el precio (USD {precio_base:,.2f}).')

        # Fechas del formulario (YYYY-MM-DD): la oferta va desde el inicio del primer día al final del último
        fecha_inicio = leer_fecha(form.get('fecha_inicio'), 'inicio', errores)
        fecha_fin = leer_fecha(form.get('fecha_fin'), 'fin', errores)
        if fecha_fin:
            fecha_fin = fecha_fin.replace(hour=23, minute=59, second=59)
        if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
            errores.append('La fecha de fin no puede ser anterior a la de inicio.')

        if errores:
            return None, errores
        activo = form.get('activo') == 'on'
        return Oferta(codigo, descripcion, tipo, valor, fecha_inicio, fecha_fin, activo), []


def leer_fecha(texto, nombre, errores):
    try:
        return datetime.strptime((texto or '').strip(), '%Y-%m-%d')
    except ValueError:
        errores.append(f'La fecha de {nombre} es obligatoria.')
        return None
