from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Manutencao, Usuario


def dia(n):
    return timezone.localdate() + timedelta(days=n)


class PedidoTests(TestCase):
    def setUp(self):
        self.ana = Usuario.objects.create_user(username="ana")
        self.bia = Usuario.objects.create_user(username="bia")
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )

    def pedido(self, retirada, devolucao, solicitante=None):
        return Emprestimo(
            solicitante=solicitante or self.ana,
            equipamento=self.camera,
            data_retirada_prevista=retirada,
            data_devolucao_prevista=devolucao,
        )

    def recusa(self, pedido):
        with self.assertRaises(ValidationError) as erro:
            pedido.clean()
        return erro.exception.messages

    def test_pedido_aceito_nasce_pendente(self):
        pedido = self.pedido(dia(0), dia(7))

        pedido.full_clean()
        pedido.save()

        self.assertEqual(pedido.status, Emprestimo.Status.PENDENTE)

    def test_retirada_antes_de_hoje_e_recusada(self):
        mensagens = self.recusa(self.pedido(dia(-1), dia(1)))

        self.assertEqual(mensagens, ["A retirada não pode ser antes de hoje."])

    def test_periodo_acima_do_prazo_e_recusado(self):
        mensagens = self.recusa(self.pedido(dia(1), dia(9)))

        self.assertEqual(mensagens, ["O prazo máximo para Câmeras é de 7 dias."])

    def test_equipamento_reservado_e_recusado(self):
        self.pedido(dia(3), dia(5), solicitante=self.bia).save()

        mensagens = self.recusa(self.pedido(dia(5), dia(6)))

        esperada = (
            "Câmera (CAM-1) não pode ser pedido nesse período: "
            "já está emprestado ou reservado em algum dia do período."
        )
        self.assertEqual(mensagens, [esperada])

    def test_equipamento_reservado_em_outro_periodo_e_aceito(self):
        self.pedido(dia(3), dia(5), solicitante=self.bia).save()

        self.pedido(dia(6), dia(8)).clean()

    def test_equipamento_em_manutencao_e_recusado(self):
        Manutencao.objects.create(
            equipamento=self.camera, motivo="Lente", registrado_por=self.bia
        )

        mensagens = self.recusa(self.pedido(dia(1), dia(2)))

        self.assertIn("está em manutenção", mensagens[0])

    def test_equipamento_fora_de_uso_e_recusado(self):
        self.camera.fora_de_uso = True
        self.camera.save()

        mensagens = self.recusa(self.pedido(dia(1), dia(2)))

        self.assertIn("está fora de uso", mensagens[0])

    def test_pedido_salvo_nao_conflita_consigo_mesmo(self):
        pedido = self.pedido(dia(1), dia(2))
        pedido.save()

        pedido.clean()

    def test_datas_invertidas_ficam_para_a_constraint(self):
        pedido = self.pedido(dia(2), dia(1))

        pedido.clean()
        with self.assertRaisesMessage(ValidationError, "antes da retirada"):
            pedido.full_clean()
