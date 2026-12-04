from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario

Status = Emprestimo.Status


def dia(n):
    return timezone.localdate() + timedelta(days=n)


class MeusEmprestimosTests(TestCase):
    def setUp(self):
        self.ana = Usuario.objects.create_user(username="ana")
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )

    def emprestimo(self, status, devolucao=None):
        devolucao = devolucao or dia(3)
        return Emprestimo.objects.create(
            solicitante=self.ana,
            equipamento=self.camera,
            data_retirada_prevista=devolucao - timedelta(days=2),
            data_devolucao_prevista=devolucao,
            status=status,
        )

    def test_atrasado(self):
        casos = [
            (Status.EM_ANDAMENTO, dia(-1), True),
            (Status.EM_ANDAMENTO, dia(0), False),
            (Status.APROVADO, dia(-1), False),
            (Status.DEVOLVIDO, dia(-1), False),
        ]
        for status, devolucao, esperado in casos:
            with self.subTest(status=status, devolucao=devolucao):
                emprestimo = self.emprestimo(status, devolucao)

                self.assertEqual(emprestimo.atrasado, esperado)
                self.assertEqual(
                    Emprestimo.objects.atrasados().contains(emprestimo), esperado
                )

    def test_cancela_pendente_e_aprovado(self):
        for status in (Status.PENDENTE, Status.APROVADO):
            with self.subTest(status=status):
                emprestimo = self.emprestimo(status)

                emprestimo.cancelar()

                emprestimo.refresh_from_db()
                self.assertEqual(emprestimo.status, Status.CANCELADO)

    def test_entregue_nao_pode_ser_cancelado(self):
        emprestimo = self.emprestimo(Status.EM_ANDAMENTO)

        with self.assertRaisesMessage(ValidationError, "só termina com a devolução"):
            emprestimo.cancelar()

        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Status.EM_ANDAMENTO)

    def test_pedido_terminado_nao_pode_ser_cancelado(self):
        for status in (Status.NEGADO, Status.CANCELADO, Status.DEVOLVIDO):
            with self.subTest(status=status):
                emprestimo = self.emprestimo(status)

                with self.assertRaises(ValidationError) as erro:
                    emprestimo.cancelar()

                esperada = (
                    f"Este pedido já terminou ({status.label.lower()}) "
                    "e não pode ser cancelado."
                )
                self.assertEqual(erro.exception.messages, [esperada])
                emprestimo.refresh_from_db()
                self.assertEqual(emprestimo.status, status)

    def test_aprova_pedido_pendente_e_registra_gestor(self):
        gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        emprestimo = self.emprestimo(Status.PENDENTE)

        emprestimo.aprovar(gestor)

        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Status.APROVADO)
        self.assertEqual(emprestimo.aprovado_por, gestor)

    def test_aprovacao_recusada_por_atraso_identifica_equipamento(self):
        gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        atrasado = self.emprestimo(Status.EM_ANDAMENTO, dia(-1))
        pedido = self.emprestimo(Status.PENDENTE, dia(3))

        with self.assertRaisesMessage(ValidationError, str(atrasado.equipamento)):
            pedido.aprovar(gestor)

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Status.PENDENTE)
        self.assertIsNone(pedido.aprovado_por)

    def test_negar_pedido_pendente_e_registra_gestor(self):
        gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        emprestimo = self.emprestimo(Status.PENDENTE)

        emprestimo.negar(gestor)

        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Status.NEGADO)
        self.assertEqual(emprestimo.aprovado_por, gestor)

    def test_decisao_recusa_pedido_que_nao_esta_pendente(self):
        gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        for status in (Status.APROVADO, Status.NEGADO, Status.CANCELADO):
            pedido = self.emprestimo(status)
            with self.subTest(status=status), self.assertRaises(ValidationError):
                pedido.aprovar(gestor)
            with self.subTest(status=status), self.assertRaises(ValidationError):
                pedido.negar(gestor)
