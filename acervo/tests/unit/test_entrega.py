from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Manutencao, Usuario


class EntregaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.solicitante = Usuario.objects.create_user(username="ana")
        cls.categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        cls.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=cls.categoria
        )
        cls.hoje = timezone.localdate()

    def emprestimo(self, equipamento=None, status=Emprestimo.Status.APROVADO):
        return Emprestimo.objects.create(
            solicitante=self.solicitante,
            equipamento=equipamento or self.camera,
            data_retirada_prevista=self.hoje,
            data_devolucao_prevista=self.hoje + timedelta(days=3),
            status=status,
        )

    def test_entrega_aprovado_abaixo_do_limite(self):
        pedido = self.emprestimo()

        pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.EM_ANDAMENTO)
        self.assertIsNotNone(pedido.data_entrega)

    def test_entrega_recusada_no_limite_sem_alterar_pedido(self):
        self.emprestimo(status=Emprestimo.Status.EM_ANDAMENTO)
        self.emprestimo(status=Emprestimo.Status.EM_ANDAMENTO)
        pedido = self.emprestimo()

        with self.assertRaisesMessage(
            ValidationError, "limite de 2 itens da categoria Câmeras"
        ):
            pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
        self.assertIsNone(pedido.data_entrega)

    def test_entrega_recusada_com_limite_de_um_item(self):
        self.categoria.limite_itens = 1
        self.categoria.save(update_fields=["limite_itens"])
        self.emprestimo(status=Emprestimo.Status.EM_ANDAMENTO)
        pedido = self.emprestimo()

        with self.assertRaisesMessage(
            ValidationError, "limite de 1 item da categoria Câmeras"
        ):
            pedido.registrar_entrega()

    def test_entrega_recusada_com_equipamento_em_manutencao(self):
        pedido = self.emprestimo()
        gestor = Usuario.objects.create_user(username="gestor")
        Manutencao.abrir(self.camera, "Reparo", gestor)

        with self.assertRaisesMessage(ValidationError, "está em manutenção"):
            pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
        self.assertIsNone(pedido.data_entrega)

    def test_entrega_recusada_com_equipamento_fora_de_uso(self):
        pedido = self.emprestimo()
        self.camera.fora_de_uso = True
        self.camera.save(update_fields=["fora_de_uso"])

        with self.assertRaisesMessage(ValidationError, "está fora de uso"):
            pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
        self.assertIsNone(pedido.data_entrega)

    def test_entrega_aceita_apos_liberar_manutencao(self):
        pedido = self.emprestimo()
        gestor = Usuario.objects.create_user(username="gestor")
        manutencao = Manutencao.abrir(self.camera, "Reparo", gestor)
        manutencao.liberar(gestor)

        pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.EM_ANDAMENTO)
        self.assertIsNotNone(pedido.data_entrega)

    def test_emprestimos_de_outras_categorias_nao_contam(self):
        outra = Categoria.objects.create(
            nome="Drones", prazo_maximo_dias=10, limite_itens=1
        )
        drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=outra
        )
        self.emprestimo(drone, Emprestimo.Status.EM_ANDAMENTO)
        self.emprestimo(drone, Emprestimo.Status.EM_ANDAMENTO)
        pedido = self.emprestimo()

        pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.EM_ANDAMENTO)
        self.assertIsNotNone(pedido.data_entrega)

    def test_pendentes_e_aprovados_nao_contam(self):
        self.emprestimo(status=Emprestimo.Status.PENDENTE)
        self.emprestimo(status=Emprestimo.Status.APROVADO)
        pedido = self.emprestimo()

        pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.EM_ANDAMENTO)

    def test_devolvidos_nao_contam(self):
        self.emprestimo(status=Emprestimo.Status.DEVOLVIDO)
        self.emprestimo(status=Emprestimo.Status.EM_ANDAMENTO)
        pedido = self.emprestimo()

        pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.EM_ANDAMENTO)

    def test_usa_limite_congelado_no_pedido(self):
        pedido = self.emprestimo()
        self.categoria.limite_itens = 1
        self.categoria.save(update_fields=["limite_itens"])
        self.emprestimo(status=Emprestimo.Status.EM_ANDAMENTO)

        pedido.registrar_entrega()

        pedido.refresh_from_db()
        self.assertEqual(pedido.limite_itens_aplicado, 2)
        self.assertEqual(pedido.status, Emprestimo.Status.EM_ANDAMENTO)

    def test_entrega_repetida_ou_status_nao_aprovado_recusada(self):
        pedido = self.emprestimo()
        pedido.registrar_entrega()
        with self.assertRaises(ValidationError):
            pedido.registrar_entrega()
        for status in (Emprestimo.Status.PENDENTE, Emprestimo.Status.NEGADO):
            nao_aprovado = self.emprestimo(status=status)
            with self.subTest(status=status), self.assertRaises(ValidationError):
                nao_aprovado.registrar_entrega()
            nao_aprovado.refresh_from_db()
            self.assertIsNone(nao_aprovado.data_entrega)
