import unittest

from cargos import buscar_cargo, cargar_cargos_desde_xlsx
from oferta_paritaria import (
    ESCENARIOS,
    MONTO_FOID_PROPUESTA,
    TASA_FUNCION_DOCENTE_PROPUESTA,
    VALOR_INDICE_BASE_ACTUAL,
    calcular_escenario,
)


class ComparadorParitariaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cargos = cargar_cargos_desde_xlsx()

    def test_meses_de_cobro_esperados(self):
        meses = [escenario["mes_cobro"] for escenario in ESCENARIOS[1:]]
        self.assertEqual(meses, ["Septiembre", "Octubre", "Noviembre", "Diciembre"])
        haberes = [escenario["haber_liquidado"] for escenario in ESCENARIOS[1:]]
        self.assertEqual(
            haberes,
            [
                "Haberes de agosto 2026",
                "Haberes de septiembre 2026",
                "Haberes de octubre 2026",
                "Haberes de noviembre 2026",
            ],
        )

    def test_valores_de_la_propuesta(self):
        self.assertAlmostEqual(ESCENARIOS[1]["valor_indice"], VALOR_INDICE_BASE_ACTUAL)
        self.assertAlmostEqual(ESCENARIOS[2]["valor_indice"], VALOR_INDICE_BASE_ACTUAL * 1.01)
        self.assertAlmostEqual(ESCENARIOS[3]["valor_indice"], VALOR_INDICE_BASE_ACTUAL * 1.01 * 1.01)
        self.assertAlmostEqual(
            ESCENARIOS[4]["valor_indice"],
            VALOR_INDICE_BASE_ACTUAL * 1.01 * 1.01 * 1.01,
        )
        self.assertEqual(ESCENARIOS[1]["monto_foid_cargo_simple"], MONTO_FOID_PROPUESTA)
        self.assertEqual(ESCENARIOS[2]["tasa_funcion_docente"], TASA_FUNCION_DOCENTE_PROPUESTA)

    def test_foid_sube_desde_cobro_septiembre(self):
        cargo = dict(buscar_cargo(self.cargos, "212"))
        cargo["cantidad"] = 1
        actual = calcular_escenario([cargo], 0, 1.0, [], ESCENARIOS[0])
        septiembre = calcular_escenario([cargo], 0, 1.0, [], ESCENARIOS[1])

        self.assertEqual(actual["noRemunerativosAutomaticosDetalle"]["foid"], 56000.00)
        self.assertEqual(
            septiembre["noRemunerativosAutomaticosDetalle"]["foid"],
            MONTO_FOID_PROPUESTA,
        )
        self.assertGreater(septiembre["netoFinal"], actual["netoFinal"])

    def test_funcion_docente_impacta_desde_cobro_octubre(self):
        cargo = dict(buscar_cargo(self.cargos, "212"))
        cargo["cantidad"] = 1
        septiembre = calcular_escenario([cargo], 0, 1.0, [], ESCENARIOS[1])
        octubre = calcular_escenario([cargo], 0, 1.0, [], ESCENARIOS[2])

        self.assertEqual(
            septiembre["componentes"]["funcionDocente"],
            round(septiembre["componentes"]["basico"] * 2.30 + 0.000000001, 2),
        )
        self.assertEqual(
            octubre["componentes"]["funcionDocente"],
            round(octubre["componentes"]["basico"] * 2.39 + 0.000000001, 2),
        )
        self.assertGreater(octubre["netoFinal"], septiembre["netoFinal"])


if __name__ == "__main__":
    unittest.main()
