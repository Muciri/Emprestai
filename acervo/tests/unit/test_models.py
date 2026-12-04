from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from acervo.models import (
    Categoria,
    Devolucao,
    Emprestimo,
    Equipamento,
    Manutencao,
    Usuario,
)


class ModelsTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(username="ana")
        self.categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=self.categoria
        )

    def emprestimo(self, retirada=date(2026, 12, 10), devolucao=date(2026, 12, 12)):
        return Emprestimo(
            solicitante=self.usuario,
            equipamento=self.camera,
            data_retirada_prevista=retirada,
            data_devolucao_prevista=devolucao,
        )

    def test_valores_iniciais(self):
        self.assertEqual(self.usuario.tipo, Usuario.Tipo.SOLICITANTE)
        self.assertFalse(self.camera.fora_de_uso)
        self.assertEqual(self.emprestimo().status, Emprestimo.Status.PENDENTE)

    def test_categoria_recusa_zero(self):
        categoria = Categoria(nome="Drones", prazo_maximo_dias=0, limite_itens=0)

        with self.assertRaises(ValidationError) as erro:
            categoria.full_clean()

        self.assertEqual(
            set(erro.exception.message_dict), {"prazo_maximo_dias", "limite_itens"}
        )

    def test_pedido_guarda_as_regras_da_categoria(self):
        emprestimo = self.emprestimo()
        emprestimo.save()

        self.categoria.prazo_maximo_dias = 3
        self.categoria.limite_itens = 1
        self.categoria.save()
        emprestimo.save()
        emprestimo.refresh_from_db()

        self.assertEqual(emprestimo.prazo_maximo_aplicado, 7)
        self.assertEqual(emprestimo.limite_itens_aplicado, 2)

    def test_pedido_le_a_categoria_do_banco(self):
        Categoria.objects.filter(pk=self.categoria.pk).update(prazo_maximo_dias=3)

        emprestimo = self.emprestimo()
        emprestimo.save()

        self.assertEqual(emprestimo.prazo_maximo_aplicado, 3)

    def test_devolucao_no_mesmo_dia_e_aceita(self):
        dia = timezone.localdate() + timedelta(days=1)
        self.emprestimo(dia, dia).full_clean(exclude=["aprovado_por"])

    def test_devolucao_antes_da_retirada_e_recusada(self):
        emprestimo = self.emprestimo(date(2026, 12, 10), date(2026, 12, 9))

        with self.assertRaisesMessage(ValidationError, "antes da retirada"):
            emprestimo.full_clean()

    def test_danificado_e_com_defeito_precisam_de_manutencao(self):
        esperado = {
            Devolucao.Condicao.BOM: False,
            Devolucao.Condicao.DANIFICADO: True,
            Devolucao.Condicao.COM_DEFEITO: True,
        }
        for condicao, precisa in esperado.items():
            with self.subTest(condicao=condicao):
                devolucao = Devolucao(condicao=condicao)
                self.assertEqual(devolucao.precisa_manutencao, precisa)

    def test_textos(self):
        emprestimo = self.emprestimo()
        devolucao = Devolucao(emprestimo=emprestimo)
        manutencao = Manutencao(equipamento=self.camera)

        self.assertEqual(str(self.categoria), "Câmeras")
        self.assertEqual(str(self.camera), "Câmera (CAM-1)")
        self.assertEqual(str(emprestimo), "Câmera (CAM-1) para ana")
        self.assertEqual(str(devolucao), "Devolução de Câmera (CAM-1) para ana")
        self.assertEqual(str(manutencao), "Manutenção de Câmera (CAM-1)")
