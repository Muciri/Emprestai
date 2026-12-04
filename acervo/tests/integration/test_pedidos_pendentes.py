from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario


class PedidosPendentesTests(TestCase):
    def setUp(self):
        self.gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        self.ana = Usuario.objects.create_user(username="ana")
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )
        self.drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=categoria
        )
        self.hoje = timezone.localdate()
        self.url = reverse("pedidos_pendentes")

    def emprestimo(self, equipamento, status, devolucao):
        return Emprestimo.objects.create(
            solicitante=self.ana,
            equipamento=equipamento,
            data_retirada_prevista=devolucao - timedelta(days=2),
            data_devolucao_prevista=devolucao,
            status=status,
        )

    def decidir(self, pedido, decisao, usuario=None):
        self.client.force_login(usuario or self.gestor)
        name = "aprovar_pedido" if decisao == "aprovar" else "negar_pedido"
        return self.client.post(reverse(name, args=[pedido.pk]), follow=True)

    def test_lista_mostra_somente_pedidos_pendentes(self):
        pendente = self.emprestimo(
            self.camera, Emprestimo.Status.PENDENTE, self.hoje + timedelta(days=3)
        )
        self.emprestimo(
            self.drone, Emprestimo.Status.APROVADO, self.hoje + timedelta(days=3)
        )
        self.client.force_login(self.gestor)

        resposta = self.client.get(self.url)

        self.assertContains(resposta, str(pendente.equipamento))
        self.assertNotContains(resposta, str(self.drone))

    def test_aprova_pedido_e_registra_gestor(self):
        pedido = self.emprestimo(
            self.camera, Emprestimo.Status.PENDENTE, self.hoje + timedelta(days=3)
        )

        resposta = self.decidir(pedido, "aprovar")

        self.assertRedirects(resposta, self.url)
        self.assertContains(resposta, "aprovado")
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)
        self.assertEqual(pedido.aprovado_por, self.gestor)

    def test_negacao_registra_gestor(self):
        pedido = self.emprestimo(
            self.camera, Emprestimo.Status.PENDENTE, self.hoje + timedelta(days=3)
        )

        resposta = self.decidir(pedido, "negar")

        self.assertContains(resposta, "negado")
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.NEGADO)
        self.assertEqual(pedido.aprovado_por, self.gestor)

    def test_negar_pedido_ja_aprovado_exibe_erro_e_preserva_status(self):
        pedido = self.emprestimo(
            self.camera, Emprestimo.Status.APROVADO, self.hoje + timedelta(days=3)
        )

        resposta = self.decidir(pedido, "negar")

        self.assertContains(resposta, "Só pedidos pendentes podem ser decididos.")
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.APROVADO)

    def test_aprovacao_recusada_com_item_atrasado(self):
        atrasado = self.emprestimo(
            self.drone, Emprestimo.Status.EM_ANDAMENTO, self.hoje - timedelta(days=1)
        )
        pedido = self.emprestimo(
            self.camera, Emprestimo.Status.PENDENTE, self.hoje + timedelta(days=3)
        )

        resposta = self.decidir(pedido, "aprovar")

        self.assertContains(resposta, str(atrasado.equipamento))
        self.assertContains(resposta, "atraso")
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.PENDENTE)
        self.assertIsNone(pedido.aprovado_por)

    def test_somente_gestor_pode_ver_e_decidir(self):
        pedido = self.emprestimo(
            self.camera, Emprestimo.Status.PENDENTE, self.hoje + timedelta(days=3)
        )
        for tipo in (Usuario.Tipo.SOLICITANTE, Usuario.Tipo.ADMINISTRADOR):
            usuario = Usuario.objects.create_user(username=tipo, tipo=tipo)
            with self.subTest(perfil=tipo):
                self.client.force_login(usuario)
                self.assertEqual(self.client.get(self.url).status_code, 403)
                self.assertEqual(
                    self.client.post(
                        reverse("aprovar_pedido", args=[pedido.pk])
                    ).status_code,
                    403,
                )
                pedido.refresh_from_db()
                self.assertEqual(pedido.status, Emprestimo.Status.PENDENTE)
                self.assertIsNone(pedido.aprovado_por)

    def test_decisao_so_por_post_e_pedido_inexistente(self):
        pedido = self.emprestimo(
            self.camera, Emprestimo.Status.PENDENTE, self.hoje + timedelta(days=3)
        )
        self.client.force_login(self.gestor)

        self.assertEqual(
            self.client.get(reverse("aprovar_pedido", args=[pedido.pk])).status_code,
            405,
        )
        self.assertEqual(
            self.client.post(reverse("aprovar_pedido", args=[9999])).status_code,
            404,
        )
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.PENDENTE)

    def test_url_de_decisao_invalida_nao_altera_pedido(self):
        pedido = self.emprestimo(
            self.camera, Emprestimo.Status.PENDENTE, self.hoje + timedelta(days=3)
        )
        self.client.force_login(self.gestor)

        resposta = self.client.post(f"/pedidos/{pedido.pk}/xyz/")

        self.assertEqual(resposta.status_code, 404)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Emprestimo.Status.PENDENTE)
