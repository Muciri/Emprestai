from django.test import TestCase

from acervo.forms import CategoriaForm


class CategoriaFormTests(TestCase):
    def test_regras_validas(self):
        form = CategoriaForm(
            {"nome": "Drones", "prazo_maximo_dias": 3, "limite_itens": 1}
        )

        self.assertTrue(form.is_valid())

    def test_prazo_e_limite_precisam_ser_ao_menos_um(self):
        form = CategoriaForm(
            {"nome": "Drones", "prazo_maximo_dias": 0, "limite_itens": 0}
        )

        self.assertFalse(form.is_valid())
        self.assertEqual(set(form.errors), {"prazo_maximo_dias", "limite_itens"})
