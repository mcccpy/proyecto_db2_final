"""Venta: documento de la colección ventas.

Usa el patrón REFERENCIA EXTENDIDA: además del _id del cliente, del vendedor y de la unidad,
copia sus datos clave (nombre, VIN, precio...). Así la factura no cambia aunque después
el auto suba de precio o el vendedor cambie de nombre.
"""
from models.auto import calcular_descuento, ahora_utc

METODOS_PAGO = {
    'efectivo': 'Efectivo',
    'transferencia_bancaria': 'Transferencia bancaria',
    'financiamiento': 'Financiamiento (a plazos)',
}


class Venta:
    def __init__(self, numero_factura, cliente, vendedor, auto, unidad, metodo, cuotas=None):
        self.numero_factura = numero_factura
        self.cliente = cliente      # documento de usuarios (rol comprador)
        self.vendedor = vendedor    # documento de usuarios (rol vendedor)
        self.auto = auto            # documento de modelos_autos
        self.unidad = unidad        # elemento del array unidades
        self.metodo = metodo
        self.cuotas = cuotas

    def to_db(self):
        precio = self.auto['precio_base']
        # Oferta: si el modelo tiene un descuento vigente, se aplica y se guarda en la venta
        descuento, monto_descuento = calcular_descuento(self.auto)
        total = round(precio - monto_descuento, 2)
        perfil_cliente = self.cliente.get('perfil_especifico') or {}
        perfil_vendedor = self.vendedor.get('perfil_especifico') or {}

        pago = {
            'metodo': self.metodo,
            'moneda': 'USD',
            'subtotal': precio,
            'total_descuentos': monto_descuento,
            'impuestos': 0.0,
            'total_pagado': total,
        }
        # A plazos: guardamos cuántas cuotas son, cuánto vale cada una y cuántas se pagaron
        if self.metodo == 'financiamiento':
            pago['plazos'] = {
                'cuotas': self.cuotas,
                'monto_cuota': round(total / self.cuotas, 2),
                'cuotas_pagadas': 0,
            }

        return {
            'numero_factura': self.numero_factura,
            'fecha_venta': ahora_utc(),
            # A plazos queda pendiente hasta pagar todas las cuotas
            'estado_venta': 'pendiente_pago' if self.metodo == 'financiamiento' else 'completada',
            'cliente': {
                'usuario_id': self.cliente['_id'],
                'nombre': self.cliente['nombre'],
                'ci_nit': perfil_cliente.get('ci_nit', ''),
                'email': self.cliente.get('email', ''),
            },
            'vendedor': {
                'usuario_id': self.vendedor['_id'],
                'nombre': self.vendedor['nombre'],
                'codigo_empleado': perfil_vendedor.get('codigo_empleado', ''),
            },
            'unidades_vendidas': [{
                'modelo_id': self.auto['_id'],
                'unidad_id': self.unidad['unidad_id'],
                'marca': self.auto['marca'],
                'modelo': self.auto['modelo'],
                'anio': self.auto['anio'],
                'vin': self.unidad['vin'],
                'color': self.unidad.get('color', ''),
                'precio_lista': precio,
                'descuento_aplicado': ({'codigo': descuento['codigo'], 'monto_descontado': monto_descuento}
                                       if descuento else None),
                'precio_final_unidad': total,
            }],
            'pago': pago,
        }
