import unittest
from unittest.mock import patch

import consultas


class ColeccionDeReportes:
    def __init__(self, reporte_anterior=None):
        self.documentos = [reporte_anterior] if reporte_anterior else []

    def find_one(self, filtro, sort=None):
        return self.documentos[-1] if self.documentos else None

    def insert_one(self, documento):
        self.documentos.append(documento)
        return type("Resultado", (), {"inserted_id": "reporte-nuevo"})()


class BaseDatosDePrueba:
    def __init__(self, reporte_anterior=None):
        self.reportes = ColeccionDeReportes(reporte_anterior)

    def __getitem__(self, nombre_coleccion):
        if nombre_coleccion == "reportes":
            return self.reportes
        raise AssertionError(f"Colección no esperada: {nombre_coleccion}")


class ColeccionVentasDePrueba:
    def __init__(self, resultados):
        self.resultados = resultados
        self.pipeline = None

    def aggregate(self, pipeline):
        self.pipeline = pipeline
        return self.resultados


class BaseDatosVentasDePrueba:
    def __init__(self, resultados):
        self.ventas = ColeccionVentasDePrueba(resultados)

    def __getitem__(self, nombre_coleccion):
        if nombre_coleccion == "ventas":
            return self.ventas
        raise AssertionError(f"Colección no esperada: {nombre_coleccion}")


class PruebasReportes(unittest.TestCase):
    def test_ranking_completo_y_top_cinco_del_dashboard(self):
        resultados = [
            {
                "auto_nombre": f"Modelo {numero}",
                "total_vendidos": 10 - numero,
                "total_usd": 1000 - numero
            }
            for numero in range(7)
        ]
        base_datos = BaseDatosVentasDePrueba(resultados)

        ranking_completo = consultas.ranking_modelos_completo(base_datos)
        top_cinco = consultas.auto_mas_vendido(base_datos)

        self.assertEqual(len(ranking_completo), 7)
        self.assertEqual(len(top_cinco), 5)
        self.assertFalse(
            any("$limit" in etapa for etapa in base_datos.ventas.pipeline)
        )

    def test_guardar_reporte_calcula_kpis_y_puestos_previos(self):
        reporte_anterior = {
            "graficos": [
                {
                    "tipo": "ventas_por_categoria",
                    "datos": [{"categoria": "SUV", "puesto_actual": 2}]
                },
                {
                    "tipo": "ranking_modelos",
                    "datos": [{"auto_nombre": "Marca Modelo", "puesto_actual": 3}]
                }
            ]
        }
        base_datos = BaseDatosDePrueba(reporte_anterior)
        categorias = [
            {"categoria": "SUV", "cantidad_vendidos": 3, "total_usd": 450000.0}
        ]
        modelos = [
            {"auto_nombre": "Marca Modelo", "total_vendidos": 4, "total_usd": 500000.0}
        ]
        por_mes = [{"mes": "2026-12", "cantidad": 3, "total_usd": 450000.0}]
        stock = [
            {
                "auto_nombre": "Marca Modelo",
                "categoria": "SUV",
                "disponibles": 7,
                "con_placa": 2,
                "sin_placa": 5
            }
        ]
        with (
            patch("consultas.ventas_por_categoria", return_value=categorias),
            patch("consultas.ranking_modelos_completo", return_value=modelos),
            patch("consultas.ventas_por_vendedor", return_value=[]),
            patch("consultas.ventas_por_mes", return_value=por_mes),
            patch("consultas.resumen_stock", return_value=stock),
            patch("consultas.descuentos_por_mes", return_value=[]),
            patch("consultas.oferta_mas_usada", return_value=None),
            patch(
                "consultas.ventas_a_plazos_pendientes",
                return_value=[{"saldo_usd": 25000.0}]
            ),
            patch(
                "consultas.resumen_consultas",
                return_value=[
                    {"tipo": "reclamo", "estado": "Abierto", "cantidad": 2}
                ]
            )
        ):
            reporte_guardado = consultas.guardar_reporte(base_datos)

        self.assertEqual(reporte_guardado["ventas"], 3)
        self.assertEqual(reporte_guardado["total_vendido"], 450000.0)
        self.assertEqual(reporte_guardado["unidades_en_stock"], 7)
        self.assertEqual(reporte_guardado["saldo_por_cobrar"], 25000.0)
        self.assertEqual(reporte_guardado["reclamos_abiertos"], 2)
        self.assertEqual(
            reporte_guardado["graficos"][0]["datos"][0]["puesto_anterior"],
            2
        )
        self.assertEqual(
            reporte_guardado["graficos"][1]["datos"][0]["puesto_anterior"],
            3
        )
        self.assertEqual(len(base_datos.reportes.documentos), 2)


if __name__ == "__main__":
    unittest.main()
