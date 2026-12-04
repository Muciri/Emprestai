from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario

Status = Emprestimo.Status


def dia(n):
    return timezone.localdate() + timedelta(days=n)


class DecisaoPedidoTests(TestCase):
    def setUp(self):
        self.solicitante = Usuario.objects.create_user(username="ana")
        self.gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )
        self.drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=categoria
        )

    def emprestimo(self, status, equipamento=None, devolucao=None):
        devolucao = devolucao or dia(3)
        return Emprestimo.objects.create(
            solicitante=self.solicitante,
            equipamento=equipamento or self.camera,
            data_retirada_prevista=devolucao - timedelta(days=2),
            data_devolucao_prevista=devolucao,
            status=status,
        )

    def test_aprova_pedido_pendente_e_registra_gestor(self):
        pedido = self.emprestimo(Status.PENDENTE)

        pedido.aprovar(self.gestor)

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Status.APROVADO)
        self.assertEqual(pedido.aprovado_por, self.gestor)

    def test_aprovacao_recusada_por_atraso_identifica_equipamento(self):
        atrasado = self.emprestimo(Status.EM_ANDAMENTO, self.drone, dia(-1))
        pedido = self.emprestimo(Status.PENDENTE, devolucao=dia(3))

        with self.assertRaisesMessage(ValidationError, str(atrasado.equipamento)):
            pedido.aprovar(self.gestor)

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Status.PENDENTE)
        self.assertIsNone(pedido.aprovado_por)

    def test_negar_pedido_pendente_e_registra_gestor(self):
        pedido = self.emprestimo(Status.PENDENTE)

        pedido.negar(self.gestor)

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Status.NEGADO)
        self.assertEqual(pedido.aprovado_por, self.gestor)

    def test_decisao_recusa_pedido_que_nao_esta_pendente(self):
        for status in (Status.APROVADO, Status.NEGADO, Status.CANCELADO):
            pedido = self.emprestimo(status)
            with self.subTest(status=status), self.assertRaises(ValidationError):
                pedido.aprovar(self.gestor)
            with self.subTest(status=status), self.assertRaises(ValidationError):
                pedido.negar(self.gestor)
