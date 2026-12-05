from datetime import timedelta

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


class DevolucaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        cls.solicitante = Usuario.objects.create_user(username="ana")
        cls.categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        cls.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=cls.categoria
        )
        cls.hoje = timezone.localdate()

    def emprestimo(self, status=Emprestimo.Status.EM_ANDAMENTO, devolucao=None):
        devolucao = devolucao or self.hoje + timedelta(days=2)
        return Emprestimo.objects.create(
            solicitante=self.solicitante,
            equipamento=self.camera,
            data_retirada_prevista=self.hoje - timedelta(days=1),
            data_devolucao_prevista=devolucao,
            data_entrega=timezone.now(),
            status=status,
        )

    def disponivel(self):
        return (
            Equipamento.objects.disponiveis(self.hoje, self.hoje)
            .filter(pk=self.camera.pk)
            .exists()
        )

    def test_bom_estado_nao_abre_manutencao_e_item_fica_disponivel(self):
        pedido = self.emprestimo()

        devolucao = pedido.registrar_devolucao(self.gestor, Devolucao.Condicao.BOM)

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.DEVOLVIDO)
        self.assertEqual(devolucao.recebido_por, self.gestor)
        self.assertFalse(Manutencao.objects.exists())
        self.assertTrue(self.disponivel())

    def test_danificado_e_com_defeito_abrem_manutencao_e_bloqueiam_disponibilidade(
        self,
    ):
        for codigo, condicao in (
            ("DANIFICADO", Devolucao.Condicao.DANIFICADO),
            ("DEFEITO", Devolucao.Condicao.COM_DEFEITO),
        ):
            with self.subTest(condicao=condicao):
                camera = Equipamento.objects.create(
                    nome=codigo,
                    codigo_patrimonio=codigo,
                    categoria=self.categoria,
                )
                emprestimo = Emprestimo.objects.create(
                    solicitante=self.solicitante,
                    equipamento=camera,
                    data_retirada_prevista=self.hoje - timedelta(days=1),
                    data_devolucao_prevista=self.hoje + timedelta(days=2),
                    status=Emprestimo.Status.EM_ANDAMENTO,
                )
                devolucao = emprestimo.registrar_devolucao(
                    self.gestor, condicao, "Ver observações"
                )
                manutencao = Manutencao.objects.get(devolucao=devolucao)
                self.assertIsNone(manutencao.data_fim)
                self.assertEqual(manutencao.equipamento, camera)
                self.assertEqual(manutencao.registrado_por, self.gestor)
                self.assertIn("Ver observações", manutencao.motivo)
                self.assertFalse(
                    Equipamento.objects.disponiveis(self.hoje, self.hoje)
                    .filter(pk=camera.pk)
                    .exists()
                )

    def test_status_invalido_recusa_sem_criar_registros(self):
        for status in (Emprestimo.Status.APROVADO, Emprestimo.Status.DEVOLVIDO):
            emprestimo = self.emprestimo(status)
            with (
                self.subTest(status=status),
                self.assertRaisesMessage(
                    ValidationError, "Só empréstimos em andamento"
                ),
            ):
                emprestimo.registrar_devolucao(self.gestor, Devolucao.Condicao.BOM)
            emprestimo.refresh_from_db()
            self.assertEqual(emprestimo.status, status)
            self.assertFalse(Devolucao.objects.filter(emprestimo=emprestimo).exists())
            self.assertFalse(
                Manutencao.objects.filter(equipamento=self.camera).exists()
            )

    def test_atrasado_pode_ser_devolvido(self):
        emprestimo = self.emprestimo(devolucao=self.hoje - timedelta(days=1))

        devolucao = emprestimo.registrar_devolucao(self.gestor, Devolucao.Condicao.BOM)

        self.assertEqual(devolucao.emprestimo.status, Emprestimo.Status.DEVOLVIDO)
