import re

from django.test import TestCase
from django.urls import reverse

from acervo.models import Categoria, Equipamento, Usuario

CODIGO_REPETIDO = "Já existe um equipamento com este código de patrimônio."


class EquipamentosTests(TestCase):
    def setUp(self):
        self.gestor = Usuario.objects.create_user(
            username="gil", tipo=Usuario.Tipo.GESTOR
        )
        self.solicitante = Usuario.objects.create_user(username="ana")
        self.admin = Usuario.objects.create_user(
            username="adm", tipo=Usuario.Tipo.ADMINISTRADOR
        )
        self.drones = Categoria.objects.create(
            nome="Drones", prazo_maximo_dias=3, limite_itens=1
        )
        self.cameras = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=self.drones
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-2", categoria=self.cameras
        )
        Equipamento.objects.create(
            nome="Câmera antiga",
            codigo_patrimonio="CAM-1",
            categoria=self.cameras,
            fora_de_uso=True,
        )
        self.lista = reverse("equipamentos")
        self.novo = reverse("equipamento_novo")
        self.editar = reverse("equipamento_editar", args=[self.camera.pk])

    def dados(self, **mudancas):
        dados = {
            "nome": "Projetor",
            "codigo_patrimonio": "PROJ-1",
            "categoria": self.cameras.pk,
        }
        dados.update(mudancas)
        return dados

    def test_gestor_ve_a_lista_por_categoria_e_codigo(self):
        self.client.force_login(self.gestor)

        resposta = self.client.get(self.lista)

        codigos = re.findall(
            r'<td data-label="Código de patrimônio">([^<]+)</td>',
            resposta.content.decode(),
        )
        self.assertEqual(codigos, ["CAM-1", "CAM-2", "DRO-1"])
        self.assertContains(resposta, '<td data-label="Situação">Fora de uso</td>')
        self.assertContains(resposta, '<td data-label="Situação">Ativo</td>', count=2)
        self.assertContains(
            resposta,
            f'<form method="get" action="{self.novo}" class="acao-principal">'
            '<button type="submit">Novo equipamento</button></form>',
            html=True,
        )
        self.assertContains(resposta, f'href="{self.editar}">Editar</a>')

    def test_lista_vazia(self):
        Equipamento.objects.all().delete()
        self.client.force_login(self.gestor)

        resposta = self.client.get(self.lista)

        self.assertContains(resposta, "Nenhum equipamento cadastrado.")

    def test_menu_mostra_o_link_so_ao_gestor(self):
        link = f'href="{self.lista}"'
        self.client.force_login(self.gestor)
        resposta = self.client.get(self.lista)
        self.assertContains(resposta, f'<a {link} aria-current="page">Equipamentos</a>')
        for usuario in (self.solicitante, self.admin):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)
                resposta = self.client.get(reverse("inicio"))
                self.assertNotContains(resposta, link)

    def test_gestor_cadastra_equipamento(self):
        self.client.force_login(self.gestor)

        resposta = self.client.post(self.novo, self.dados(), follow=True)

        self.assertRedirects(resposta, self.lista)
        self.assertContains(resposta, "Equipamento Projetor (PROJ-1) salvo.")
        projetor = Equipamento.objects.get(codigo_patrimonio="PROJ-1")
        self.assertEqual(projetor.nome, "Projetor")
        self.assertEqual(projetor.categoria, self.cameras)
        self.assertFalse(projetor.fora_de_uso)

    def test_gestor_edita_equipamento(self):
        self.client.force_login(self.gestor)

        resposta = self.client.post(
            self.editar,
            self.dados(
                nome="Câmera reserva",
                codigo_patrimonio="CAM-3",
                categoria=self.drones.pk,
                fora_de_uso="on",
            ),
            follow=True,
        )

        self.assertRedirects(resposta, self.lista)
        self.assertContains(resposta, "Equipamento Câmera reserva (CAM-3) salvo.")
        self.camera.refresh_from_db()
        self.assertEqual(self.camera.nome, "Câmera reserva")
        self.assertEqual(self.camera.codigo_patrimonio, "CAM-3")
        self.assertEqual(self.camera.categoria, self.drones)
        self.assertTrue(self.camera.fora_de_uso)

    def test_codigo_repetido_e_recusado(self):
        self.client.force_login(self.gestor)

        resposta = self.client.post(self.novo, self.dados(codigo_patrimonio="DRO-1"))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, CODIGO_REPETIDO)
        self.assertEqual(Equipamento.objects.count(), 3)
        self.assertFalse(Equipamento.objects.filter(nome="Projetor").exists())

    def test_codigo_repetido_e_recusado_ao_editar(self):
        self.client.force_login(self.gestor)

        resposta = self.client.post(self.editar, self.dados(codigo_patrimonio="DRO-1"))

        self.assertContains(resposta, CODIGO_REPETIDO)
        self.camera.refresh_from_db()
        self.assertEqual(self.camera.codigo_patrimonio, "CAM-2")

    def test_editar_aceita_o_proprio_codigo(self):
        self.client.force_login(self.gestor)

        resposta = self.client.post(
            self.editar, self.dados(nome="Câmera nova", codigo_patrimonio="CAM-2")
        )

        self.assertRedirects(resposta, self.lista)
        self.camera.refresh_from_db()
        self.assertEqual(self.camera.nome, "Câmera nova")

    def test_editar_equipamento_inexistente_retorna_404(self):
        self.client.force_login(self.gestor)

        resposta = self.client.get(reverse("equipamento_editar", args=[9999]))

        self.assertEqual(resposta.status_code, 404)

    def test_outros_perfis_recebem_403_e_o_banco_nao_muda(self):
        for usuario in (self.solicitante, self.admin):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)

                respostas = [
                    self.client.get(self.lista),
                    self.client.get(self.novo),
                    self.client.get(self.editar),
                    self.client.post(self.novo, self.dados()),
                    self.client.post(self.editar, self.dados(nome="Outro nome")),
                ]

                for resposta in respostas:
                    self.assertEqual(resposta.status_code, 403)
                self.assertEqual(Equipamento.objects.count(), 3)
                self.camera.refresh_from_db()
                self.assertEqual(self.camera.nome, "Câmera")

    def test_anonimo_vai_para_o_login(self):
        for url in (self.lista, self.novo, self.editar):
            with self.subTest(url=url):
                resposta = self.client.post(url, self.dados())

                self.assertRedirects(resposta, f"{reverse('entrar')}?next={url}")
        self.assertEqual(Equipamento.objects.count(), 3)

    def test_disponiveis_mostra_o_novo_e_esconde_o_fora_de_uso(self):
        self.client.force_login(self.gestor)
        self.client.post(self.novo, self.dados())
        projetor = Equipamento.objects.get(codigo_patrimonio="PROJ-1")
        pedir = reverse("pedir", args=[projetor.pk])

        self.client.force_login(self.solicitante)
        antes = self.client.get(reverse("disponiveis"))
        self.client.force_login(self.gestor)
        self.client.post(
            reverse("equipamento_editar", args=[projetor.pk]),
            self.dados(fora_de_uso="on"),
        )
        self.client.force_login(self.solicitante)
        depois = self.client.get(reverse("disponiveis"))

        self.assertContains(antes, pedir)
        self.assertNotContains(depois, pedir)
