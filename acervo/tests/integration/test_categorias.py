from datetime import date

from django.test import TestCase
from django.urls import reverse

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario


class CategoriasTests(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username="admin", tipo=Usuario.Tipo.ADMINISTRADOR
        )
        self.solicitante = Usuario.objects.create_user(username="ana")
        self.gestor = Usuario.objects.create_user(
            username="gil", tipo=Usuario.Tipo.GESTOR
        )
        self.categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=self.categoria
        )
        self.editar = reverse("categoria_editar", args=[self.categoria.pk])

    def pedir(self, dia):
        return Emprestimo.objects.create(
            solicitante=self.solicitante,
            equipamento=self.camera,
            data_retirada_prevista=date(2026, 12, dia),
            data_devolucao_prevista=date(2026, 12, dia + 1),
        )

    def test_administrador_ve_as_regras(self):
        self.client.force_login(self.admin)

        resposta = self.client.get(reverse("categorias"))

        self.assertContains(resposta, "Câmeras")
        self.assertContains(resposta, "7 dias")
        self.assertContains(resposta, "2 itens")
        self.assertContains(
            resposta,
            f'<form method="get" action="{reverse("categoria_nova")}" '
            'class="acao-principal"><button type="submit">Nova categoria</button></form>',
            html=True,
        )

    def test_administrador_cria_categoria(self):
        self.client.force_login(self.admin)

        resposta = self.client.post(
            reverse("categoria_nova"),
            {"nome": "Drones", "prazo_maximo_dias": 3, "limite_itens": 1},
            follow=True,
        )

        self.assertRedirects(resposta, reverse("categorias"))
        self.assertContains(resposta, "Regras de Drones salvas.")
        drones = Categoria.objects.get(nome="Drones")
        self.assertEqual((drones.prazo_maximo_dias, drones.limite_itens), (3, 1))

    def test_alteracao_vale_so_para_pedidos_feitos_depois(self):
        anterior = self.pedir(10)
        self.client.force_login(self.admin)

        self.client.post(
            self.editar, {"nome": "Câmeras", "prazo_maximo_dias": 3, "limite_itens": 1}
        )
        posterior = self.pedir(20)

        anterior.refresh_from_db()
        self.assertEqual(
            (anterior.prazo_maximo_aplicado, anterior.limite_itens_aplicado), (7, 2)
        )
        self.assertEqual(
            (posterior.prazo_maximo_aplicado, posterior.limite_itens_aplicado), (3, 1)
        )

    def test_regra_invalida_nao_altera_a_categoria(self):
        self.client.force_login(self.admin)

        resposta = self.client.post(
            self.editar, {"nome": "Câmeras", "prazo_maximo_dias": 0, "limite_itens": 2}
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertTrue(resposta.context["form"].errors)
        self.categoria.refresh_from_db()
        self.assertEqual(self.categoria.prazo_maximo_dias, 7)

    def test_outros_perfis_nao_veem_nem_alteram(self):
        for usuario in (self.solicitante, self.gestor):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)

                lista = self.client.get(reverse("categorias"))
                criar = self.client.post(
                    reverse("categoria_nova"),
                    {"nome": "Drones", "prazo_maximo_dias": 3, "limite_itens": 1},
                )
                alterar = self.client.post(
                    self.editar,
                    {"nome": "Câmeras", "prazo_maximo_dias": 1, "limite_itens": 1},
                )

                self.assertEqual(lista.status_code, 403)
                self.assertContains(criar, "Seu perfil não tem acesso", status_code=403)
                self.assertEqual(alterar.status_code, 403)
                self.assertFalse(Categoria.objects.filter(nome="Drones").exists())
                self.categoria.refresh_from_db()
                self.assertEqual(self.categoria.prazo_maximo_dias, 7)

    def test_anonimo_vai_para_o_login(self):
        resposta = self.client.post(
            self.editar, {"nome": "Câmeras", "prazo_maximo_dias": 1, "limite_itens": 1}
        )

        self.assertRedirects(resposta, f"/entrar/?next={self.editar}")
        self.categoria.refresh_from_db()
        self.assertEqual(self.categoria.prazo_maximo_dias, 7)

    def test_categoria_inexistente(self):
        self.client.force_login(self.admin)

        resposta = self.client.get(reverse("categoria_editar", args=[999]))

        self.assertEqual(resposta.status_code, 404)

    def test_menu_mostra_categorias_so_ao_administrador(self):
        link = f'href="{reverse("categorias")}"'
        for usuario, aparece in ((self.admin, True), (self.gestor, False)):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)
                resposta = self.client.get(reverse("inicio"))
                self.assertEqual(link in resposta.content.decode(), aparece)
