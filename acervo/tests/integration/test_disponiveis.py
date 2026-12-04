from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario


class DisponiveisTests(TestCase):
    def setUp(self):
        self.solicitante = Usuario.objects.create_user(username="ana")
        cameras = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.drones = Categoria.objects.create(
            nome="Drones", prazo_maximo_dias=3, limite_itens=1
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera Canon", codigo_patrimonio="CAM-1", categoria=cameras
        )
        Equipamento.objects.create(
            nome="Drone DJI", codigo_patrimonio="DRO-1", categoria=self.drones
        )
        Equipamento.objects.create(
            nome="Câmera Velha",
            codigo_patrimonio="CAM-2",
            categoria=cameras,
            fora_de_uso=True,
        )
        self.hoje = timezone.localdate()
        self.url = reverse("disponiveis")

    def consultar(self, **filtro):
        self.client.force_login(self.solicitante)
        return self.client.get(self.url, filtro)

    def test_lista_so_os_disponiveis(self):
        resposta = self.consultar()

        self.assertContains(resposta, "Câmera Canon")
        self.assertContains(resposta, "Drone DJI")
        self.assertNotContains(resposta, "Câmera Velha")
        self.assertContains(resposta, f"Período: {self.hoje:%d/%m/%Y}</p>")

    def test_filtra_por_categoria(self):
        resposta = self.consultar(categoria=self.drones.pk)

        self.assertContains(resposta, "Drone DJI")
        self.assertNotContains(resposta, "Câmera Canon")

    def test_filtra_por_periodo(self):
        inicio = self.hoje + timedelta(days=10)
        Emprestimo.objects.create(
            solicitante=self.solicitante,
            equipamento=self.camera,
            data_retirada_prevista=inicio,
            data_devolucao_prevista=inicio + timedelta(days=2),
        )

        no_periodo = self.consultar(retirada=inicio, devolucao=inicio)
        depois = self.consultar(retirada=inicio + timedelta(days=3))

        self.assertNotContains(no_periodo, "Câmera Canon")
        self.assertContains(no_periodo, "Drone DJI")
        self.assertContains(depois, "Câmera Canon")
        self.assertContains(no_periodo, f"Período: {inicio:%d/%m/%Y}</p>")
        self.assertContains(
            depois, f"Período: {inicio + timedelta(days=3):%d/%m/%Y}</p>"
        )

    def test_periodo_invertido_mostra_o_erro(self):
        resposta = self.consultar(
            retirada=self.hoje + timedelta(days=2), devolucao=self.hoje
        )

        self.assertContains(resposta, "A devolução não pode ser antes da retirada.")
        self.assertNotContains(resposta, "Drone DJI")

    def test_nenhum_disponivel(self):
        Equipamento.objects.filter(categoria=self.drones).update(fora_de_uso=True)

        resposta = self.consultar(categoria=self.drones.pk)

        self.assertContains(resposta, "Nenhum equipamento disponível nesse período.")

    def test_outros_perfis_nao_acessam(self):
        for tipo in (Usuario.Tipo.GESTOR, Usuario.Tipo.ADMINISTRADOR):
            with self.subTest(perfil=tipo):
                usuario = Usuario.objects.create_user(username=tipo, tipo=tipo)
                self.client.force_login(usuario)

                resposta = self.client.get(self.url)

                self.assertContains(
                    resposta, "Seu perfil não tem acesso", status_code=403
                )
                self.assertNotContains(resposta, "Câmera Canon", status_code=403)

    def test_anonimo_vai_para_o_login(self):
        resposta = self.client.get(self.url)

        self.assertRedirects(resposta, f"/entrar/?next={self.url}")

    def test_menu_mostra_o_link_so_ao_solicitante(self):
        gestor = Usuario.objects.create_user(username="gil", tipo=Usuario.Tipo.GESTOR)
        link = f'href="{self.url}"'
        for usuario, aparece in ((self.solicitante, True), (gestor, False)):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)
                resposta = self.client.get(reverse("inicio"))
                self.assertEqual(link in resposta.content.decode(), aparece)
