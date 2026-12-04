from django.test import TestCase
from django.urls import reverse

from acervo.models import Usuario


class BaseTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username="ana",
            password="senha-de-teste",
            first_name="Ana",
            tipo=Usuario.Tipo.GESTOR,
        )

    def test_inicio_pede_login(self):
        resposta = self.client.get(reverse("inicio"))

        self.assertRedirects(resposta, "/entrar/?next=/")

    def test_login_leva_ao_inicio_com_o_perfil(self):
        resposta = self.client.post(
            reverse("entrar"),
            {"username": "ana", "password": "senha-de-teste"},
            follow=True,
        )

        self.assertRedirects(resposta, reverse("inicio"))
        self.assertContains(resposta, "Olá, Ana")
        self.assertContains(resposta, "Você entrou como gestor do acervo.")

    def test_senha_errada_nao_entra(self):
        resposta = self.client.post(
            reverse("entrar"), {"username": "ana", "password": "errada"}
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(resposta.context["user"].is_authenticated)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_sair_encerra_a_sessao(self):
        self.client.force_login(self.usuario)

        resposta = self.client.post(reverse("sair"))

        self.assertRedirects(resposta, reverse("entrar"))
        self.assertNotIn("_auth_user_id", self.client.session)
