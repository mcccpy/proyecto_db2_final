"""Pruebas de la HU-03: descuentos por mes y oferta más usada."""
import unittest

import consultas
from tests.test_reportes import BaseDatosVentasDePrueba


class PruebasDescuentos(unittest.TestCase):
    def test_descuentos_por_mes_devuelve_los_meses_de_la_agregacion(self):
        meses = [
            {"mes": "2026-11", "total_descontado": 0, "ventas_con_descuento": 0},
            {"mes": "2026-12", "total_descontado": 2100.0, "ventas_con_descuento": 3},
        ]
        base_datos = BaseDatosVentasDePrueba(meses)

        self.assertEqual(consultas.descuentos_por_mes(base_datos), meses)
        # La primera etapa descarta las ventas canceladas
        self.assertEqual(
            base_datos.ventas.pipeline[0],
            {"$match": {"estado_venta": {"$ne": "cancelada"}}}
        )

    def test_oferta_mas_usada_devuelve_la_primera(self):
        oferta = {"codigo": "BONO2026", "veces_usada": 3, "total_descontado": 4500.0}
        base_datos = BaseDatosVentasDePrueba([oferta])

        self.assertEqual(consultas.oferta_mas_usada(base_datos), oferta)

    def test_oferta_mas_usada_sin_ofertas_devuelve_none(self):
        # Si nadie usó ofertas la función no falla: devuelve None
        base_datos = BaseDatosVentasDePrueba([])

        self.assertIsNone(consultas.oferta_mas_usada(base_datos))


if __name__ == "__main__":
    unittest.main()
