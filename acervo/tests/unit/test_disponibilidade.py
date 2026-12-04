from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Manutencao, Usuario

Status = Emprestimo.Status


def dia(n):
    return timezone.localdate() + timedelta(days=n)


class DisponibilidadeTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(username="ana")
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )

    def emprestimo(self, status, retirada, devolucao):
        return Emprestimo.objects.create(
            solicitante=self.usuario,
            equipamento=self.camera,
            data_retirada_prevista=retirada,
            data_devolucao_prevista=devolucao,
            status=status,
        )

    def disponivel(self, inicio, fim):
        return Equipamento.objects.disponiveis(inicio, fim).contains(self.camera)

    def test_sem_pedidos_esta_disponivel(self):
        self.assertTrue(self.disponivel(dia(0), dia(3)))

    def test_fora_de_uso_nao_aparece(self):
        self.camera.fora_de_uso = True
        self.camera.save()

        self.assertFalse(self.disponivel(dia(0), dia(3)))

    def test_manutencao_aberta_bloqueia_qualquer_periodo(self):
        Manutencao.objects.create(
            equipamento=self.camera, motivo="Lente", registrado_por=self.usuario
        )

        self.assertFalse(self.disponivel(dia(30), dia(31)))

    def test_manutencao_encerrada_nao_bloqueia(self):
        Manutencao.objects.create(
            equipamento=self.camera,
            motivo="Lente",
            registrado_por=self.usuario,
            data_fim=timezone.now(),
        )

        self.assertTrue(self.disponivel(dia(0), dia(3)))

    def test_pedido_que_reserva_bloqueia_o_periodo(self):
        for status in (Status.PENDENTE, Status.APROVADO, Status.EM_ANDAMENTO):
            with self.subTest(status=status):
                pedido = self.emprestimo(status, dia(2), dia(4))

                self.assertFalse(self.disponivel(dia(3), dia(3)))
                pedido.delete()

    def test_pedido_encerrado_nao_bloqueia(self):
        for status in (Status.NEGADO, Status.CANCELADO, Status.DEVOLVIDO):
            with self.subTest(status=status):
                pedido = self.emprestimo(status, dia(2), dia(4))

                self.assertTrue(self.disponivel(dia(2), dia(4)))
                pedido.delete()

    def test_fronteira_das_datas(self):
        self.emprestimo(Status.APROVADO, dia(5), dia(8))
        casos = {
            (dia(1), dia(4)): True,
            (dia(1), dia(5)): False,
            (dia(8), dia(10)): False,
            (dia(9), dia(10)): True,
        }
        for (inicio, fim), esperado in casos.items():
            with self.subTest(inicio=inicio, fim=fim):
                self.assertEqual(self.disponivel(inicio, fim), esperado)

    def test_emprestimo_atrasado_bloqueia_qualquer_periodo(self):
        self.emprestimo(Status.EM_ANDAMENTO, dia(-5), dia(-1))

        self.assertFalse(self.disponivel(dia(30), dia(31)))

    def test_devolvido_com_data_passada_nao_bloqueia(self):
        self.emprestimo(Status.DEVOLVIDO, dia(-5), dia(-1))

        self.assertTrue(self.disponivel(dia(0), dia(1)))
