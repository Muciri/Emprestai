from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Manutencao, Usuario


class EntregaIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        cls.solicitante = Usuario.objects.create_user(username="ana")
        cls.admin = Usuario.objects.create_user(
            username="admin", tipo=Usuario.Tipo.ADMINISTRADOR
        )
        cls.categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        cls.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=cls.categoria
        )
        categoria_drones = Categoria.objects.create(
            nome="Drones", prazo_maximo_dias=10, limite_itens=1
        )
        cls.drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=categoria_drones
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

    def url_entrega(self, emprestimo):
        return reverse("registrar_entrega", args=[emprestimo.pk])

    def test_gestor_registra_entrega(self):
        emprestimo = self.emprestimo()
        self.client.force_login(self.gestor)

        resposta = self.client.post(self.url_entrega(emprestimo), follow=True)

        self.assertRedirects(resposta, reverse("emprestimos_aprovados"))
        self.assertContains(resposta, "Entrega de Câmera (CAM-1) registrada.")
        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Emprestimo.Status.EM_ANDAMENTO)
        self.assertIsNotNone(emprestimo.data_entrega)

    def test_recusa_acima_do_limite_preserva_estado(self):
        self.emprestimo(self.camera, Emprestimo.Status.EM_ANDAMENTO)
        self.emprestimo(self.camera, Emprestimo.Status.EM_ANDAMENTO)
        pedido = self.emprestimo()
        self.client.force_login(self.gestor)

        resposta = self.client.post(self.url_entrega(pedido), follow=True)

        self.assertContains(resposta, "limite de 2 itens da categoria Câmeras")
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
        self.assertIsNone(pedido.data_entrega)

    def test_recusa_entrega_em_manutencao_e_aceita_depois_da_liberacao(self):
        pedido = self.emprestimo()
        manutencao = Manutencao.abrir(self.camera, "Reparo", self.gestor)
        self.client.force_login(self.gestor)

        recusada = self.client.post(self.url_entrega(pedido), follow=True)

        self.assertContains(recusada, "está em manutenção")
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
        self.assertIsNone(pedido.data_entrega)

        manutencao.liberar(self.gestor)
        aceita = self.client.post(self.url_entrega(pedido), follow=True)

        self.assertContains(aceita, "Entrega de Câmera (CAM-1) registrada.")
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.EM_ANDAMENTO)
        self.assertIsNotNone(pedido.data_entrega)

    def test_solicitante_e_administrador_recebem_403_sem_mudar_banco(self):
        pedido = self.emprestimo()
        for usuario in (self.solicitante, self.admin):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)
                resposta = self.client.post(self.url_entrega(pedido))
                self.assertEqual(resposta.status_code, 403)
                pedido.refresh_from_db()
                self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
                self.assertIsNone(pedido.data_entrega)

    def test_get_nao_altera_banco(self):
        pedido = self.emprestimo()
        self.client.force_login(self.gestor)

        resposta = self.client.get(self.url_entrega(pedido))

        self.assertEqual(resposta.status_code, 405)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
        self.assertIsNone(pedido.data_entrega)

    def test_id_inexistente_retorna_404(self):
        self.client.force_login(self.gestor)

        resposta = self.client.post(reverse("registrar_entrega", args=[9999]))

        self.assertEqual(resposta.status_code, 404)

    def test_anonimo_e_redirecionado_para_login(self):
        pedido = self.emprestimo()
        url = self.url_entrega(pedido)

        resposta = self.client.post(url)

        self.assertRedirects(resposta, f"/entrar/?next={url}")
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
        self.assertIsNone(pedido.data_entrega)
