from datetime import date

from django.test import TestCase
from django.utils import timezone

from acervo.forms import CategoriaForm, DisponiveisForm, EquipamentoForm
from acervo.models import Categoria, Equipamento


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


class DisponiveisFormTests(TestCase):
    def test_sem_periodo_vale_hoje(self):
        form = DisponiveisForm({})

        self.assertTrue(form.is_valid())
        hoje = timezone.localdate()
        self.assertEqual(form.cleaned_data["retirada"], hoje)
        self.assertEqual(form.cleaned_data["devolucao"], hoje)

    def test_so_retirada_vale_um_dia(self):
        form = DisponiveisForm({"retirada": "2026-12-20"})

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["devolucao"], date(2026, 12, 20))

    def test_devolucao_antes_da_retirada(self):
        form = DisponiveisForm({"retirada": "2026-12-20", "devolucao": "2026-12-19"})

        self.assertFalse(form.is_valid())
        self.assertIn("antes da retirada", str(form.non_field_errors()))


class EquipamentoFormTests(TestCase):
    def setUp(self):
        self.cameras = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=self.cameras
        )

    def dados(self, codigo):
        return {
            "nome": "Câmera",
            "codigo_patrimonio": codigo,
            "categoria": self.cameras.pk,
        }

    def test_codigo_novo_e_aceito(self):
        form = EquipamentoForm(self.dados("CAM-2"))

        self.assertTrue(form.is_valid())

    def test_codigo_repetido_e_recusado_com_a_mensagem(self):
        form = EquipamentoForm(self.dados("CAM-1"))

        self.assertFalse(form.is_valid())
        self.assertEqual(
            form.errors["codigo_patrimonio"],
            ["Já existe um equipamento com este código de patrimônio."],
        )

    def test_o_proprio_codigo_e_aceito_ao_editar(self):
        form = EquipamentoForm(self.dados("CAM-1"), instance=self.camera)

        self.assertTrue(form.is_valid())

    def test_categorias_em_ordem_alfabetica(self):
        Categoria.objects.create(nome="Drones", prazo_maximo_dias=3, limite_itens=1)
        Categoria.objects.create(nome="Antenas", prazo_maximo_dias=3, limite_itens=1)

        nomes = [c.nome for c in EquipamentoForm().fields["categoria"].queryset]

        self.assertEqual(nomes, ["Antenas", "Câmeras", "Drones"])
