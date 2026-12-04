from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario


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
        self.retirada = timezone.localdate() + timedelta(days=2)
        self.devolucao = self.retirada + timedelta(days=3)
        self.url = reverse("pedir", args=[self.camera.pk])

    def pedir(self, usuario=None):
        self.client.force_login(usuario or self.ana)
        return self.client.post(
            self.url,
            {
                "data_retirada_prevista": self.retirada,
                "data_devolucao_prevista": self.devolucao,
            },
            follow=True,
        )

    def test_link_pedir_leva_o_periodo_da_consulta(self):
        self.client.force_login(self.ana)

        resposta = self.client.get(
            reverse("disponiveis"),
            {"retirada": self.retirada, "devolucao": self.devolucao},
        )
        link = f"{self.url}?retirada={self.retirada}&amp;devolucao={self.devolucao}"
        formulario = self.client.get(
            self.url, {"retirada": self.retirada, "devolucao": self.devolucao}
        )

        self.assertContains(resposta, f'href="{link}"')
        self.assertContains(formulario, f'value="{self.retirada:%Y-%m-%d}"')
        self.assertContains(formulario, f'value="{self.devolucao:%Y-%m-%d}"')

    def test_pedido_aceito(self):
        resposta = self.pedir()

        self.assertRedirects(resposta, reverse("meus_emprestimos"))
        self.assertContains(resposta, "Pedido de Câmera (CAM-1) enviado.")
        pedido = Emprestimo.objects.get()
        self.assertEqual(pedido.solicitante, self.ana)
        self.assertEqual(pedido.status, Emprestimo.Status.PENDENTE)
        self.assertEqual(
            (pedido.data_retirada_prevista, pedido.data_devolucao_prevista),
            (self.retirada, self.devolucao),
        )

    def test_conflito_de_datas_e_recusado(self):
        Emprestimo.objects.create(
            solicitante=self.bia,
            equipamento=self.camera,
            data_retirada_prevista=self.devolucao,
            data_devolucao_prevista=self.devolucao + timedelta(days=1),
        )

        resposta = self.pedir()

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(
            resposta,
            "Câmera (CAM-1) não pode ser pedido nesse período: "
            "já está emprestado ou reservado em algum dia do período.",
        )
        self.assertEqual(Emprestimo.objects.count(), 1)
        self.assertFalse(Emprestimo.objects.filter(solicitante=self.ana).exists())

    def test_prazo_acima_do_maximo_e_recusado(self):
        self.devolucao = self.retirada + timedelta(days=8)

        resposta = self.pedir()

        self.assertContains(resposta, "O prazo máximo para Câmeras é de 7 dias.")
        self.assertFalse(Emprestimo.objects.exists())

    def test_outros_perfis_nao_pedem(self):
        for tipo in (Usuario.Tipo.GESTOR, Usuario.Tipo.ADMINISTRADOR):
            with self.subTest(perfil=tipo):
                usuario = Usuario.objects.create_user(username=tipo, tipo=tipo)

                resposta = self.pedir(usuario)

                self.assertContains(
                    resposta, "Seu perfil não tem acesso", status_code=403
                )
                self.assertFalse(Emprestimo.objects.exists())

    def test_anonimo_vai_para_o_login(self):
        resposta = self.client.post(self.url, {})

        self.assertRedirects(resposta, f"/entrar/?next={self.url}")
        self.assertFalse(Emprestimo.objects.exists())

    def test_equipamento_inexistente(self):
        self.client.force_login(self.ana)

        resposta = self.client.get(reverse("pedir", args=[999]))

        self.assertEqual(resposta.status_code, 404)
