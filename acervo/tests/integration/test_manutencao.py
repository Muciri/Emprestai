from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import Categoria, Equipamento, Manutencao, Usuario


class ManutencaoIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        cls.solicitante = Usuario.objects.create_user(username="ana")
        cls.admin = Usuario.objects.create_user(
            username="admin", tipo=Usuario.Tipo.ADMINISTRADOR
        )
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        cls.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )
        cls.hoje = timezone.localdate()

    def manutencao(self, motivo="Reparo"):
        return Manutencao.abrir(self.camera, motivo, self.gestor)

    def test_gestor_cria_e_libera_manutencao(self):
        self.client.force_login(self.gestor)
        url = reverse("registrar_manutencao", args=[self.camera.pk])

        resposta = self.client.post(url, {"motivo": "Troca de lente"}, follow=True)

        self.assertContains(resposta, "enviado para manutenção")
        manutencao = Manutencao.objects.get(equipamento=self.camera)
        self.assertEqual(manutencao.registrado_por, self.gestor)
        liberar = reverse("liberar_manutencao", args=[manutencao.pk])
        resposta = self.client.post(liberar, follow=True)
        self.assertContains(resposta, "liberado da manutenção")
        manutencao.refresh_from_db()
        self.assertIsNotNone(manutencao.data_fim)
        self.assertEqual(manutencao.liberado_por, self.gestor)

    def test_formulario_invalido_nao_altera_banco(self):
        self.client.force_login(self.gestor)

        resposta = self.client.post(
            reverse("registrar_manutencao", args=[self.camera.pk]), {"motivo": ""}
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Este campo é obrigatório.")
        self.assertFalse(Manutencao.objects.exists())

    def test_equipamento_com_manutencao_aberta_exibe_erro(self):
        existente = self.manutencao()
        self.client.force_login(self.gestor)

        resposta = self.client.post(
            reverse("registrar_manutencao", args=[self.camera.pk]),
            {"motivo": "Outro reparo"},
        )

        self.assertContains(resposta, "já possui uma manutenção em aberto")
        self.assertEqual(Manutencao.objects.count(), 1)
        existente.refresh_from_db()
        self.assertIsNone(existente.data_fim)

    def test_equipamento_inexistente_retorna_404(self):
        self.client.force_login(self.gestor)

        resposta = self.client.get(reverse("registrar_manutencao", args=[9999]))

        self.assertEqual(resposta.status_code, 404)

    def test_libera_duas_vezes_exibe_erro_sem_alteracao(self):
        manutencao = self.manutencao()
        self.client.force_login(self.gestor)
        url = reverse("liberar_manutencao", args=[manutencao.pk])
        self.client.post(url)
        manutencao.refresh_from_db()
        data_fim = manutencao.data_fim

        resposta = self.client.post(url, follow=True)

        self.assertContains(resposta, "Esta manutenção já foi encerrada.")
        manutencao.refresh_from_db()
        self.assertEqual(manutencao.data_fim, data_fim)

    def test_manutencao_inexistente_retorna_404(self):
        self.client.force_login(self.gestor)

        resposta = self.client.post(reverse("liberar_manutencao", args=[9999]))

        self.assertEqual(resposta.status_code, 404)

    def test_somente_gestor_acessa_telas_e_banco_nao_muda(self):
        manutencao = self.manutencao()
        for usuario in (self.solicitante, self.admin):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)
                lista = self.client.get(reverse("manutencoes"))
                registro = self.client.post(
                    reverse("registrar_manutencao", args=[self.camera.pk]),
                    {"motivo": "Outro"},
                )
                liberacao = self.client.post(
                    reverse("liberar_manutencao", args=[manutencao.pk])
                )
                historico = self.client.get(
                    reverse("historico_manutencao", args=[self.camera.pk])
                )
                self.assertEqual(lista.status_code, 403)
                self.assertEqual(registro.status_code, 403)
                self.assertEqual(liberacao.status_code, 403)
                self.assertEqual(historico.status_code, 403)
                manutencao.refresh_from_db()
                self.assertIsNone(manutencao.data_fim)
                self.assertEqual(Manutencao.objects.count(), 1)

    def test_anonimo_e_redirecionado_para_login(self):
        manutencao = self.manutencao()
        url = reverse("liberar_manutencao", args=[manutencao.pk])

        resposta = self.client.post(url)

        self.assertRedirects(resposta, f"/entrar/?next={url}")
        manutencao.refresh_from_db()
        self.assertIsNone(manutencao.data_fim)

    def test_listagem_e_historico_mostram_periodos_abertos_e_encerrados(self):
        antiga = self.manutencao("Primeiro período")
        antiga.data_inicio = timezone.now() - timedelta(days=4)
        antiga.save(update_fields=["data_inicio"])
        antiga.liberar(self.gestor)
        aberta = self.manutencao("Segundo período")
        self.client.force_login(self.gestor)

        lista = self.client.get(reverse("manutencoes"))
        historico = self.client.get(
            reverse("historico_manutencao", args=[self.camera.pk])
        )

        self.assertContains(lista, "Primeiro período")
        self.assertContains(lista, "Segundo período")
        self.assertContains(lista, "Encerrada")
        self.assertContains(lista, "Em aberto")
        self.assertContains(historico, "Primeiro período")
        self.assertContains(historico, "Segundo período")
        self.assertContains(
            historico, timezone.localtime(antiga.data_inicio).strftime("%d/%m/%Y")
        )
        self.assertContains(
            historico, timezone.localtime(aberta.data_inicio).strftime("%d/%m/%Y")
        )

    def test_historico_de_equipamento_inexistente_retorna_404(self):
        self.client.force_login(self.gestor)

        resposta = self.client.get(reverse("historico_manutencao", args=[9999]))

        self.assertEqual(resposta.status_code, 404)

    def test_libercao_so_por_post(self):
        manutencao = self.manutencao()
        self.client.force_login(self.gestor)

        resposta = self.client.get(reverse("liberar_manutencao", args=[manutencao.pk]))

        self.assertEqual(resposta.status_code, 405)
        manutencao.refresh_from_db()
        self.assertIsNone(manutencao.data_fim)


class BuscaNaManutencaoTests(TestCase):
    def setUp(self):
        self.gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )
        self.drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=categoria
        )
        self.url = reverse("manutencoes")

    def lista(self, busca=None):
        self.client.force_login(self.gestor)
        return self.client.get(self.url, {"busca": busca} if busca else {})

    def mostra(self, resposta, equipamento):
        # o link de registrar só aparece na lista de envio para manutenção
        link = reverse("registrar_manutencao", args=[equipamento.pk])
        return link in resposta.content.decode()

    def test_formulario_de_busca(self):
        resposta = self.lista()

        self.assertContains(
            resposta, '<form method="get" action="#enviar" class="filtro">'
        )
        self.assertContains(resposta, "Buscar equipamento")
        self.assertTrue(self.mostra(resposta, self.camera))
        self.assertTrue(self.mostra(resposta, self.drone))

    def test_busca_por_nome_e_por_codigo_sem_diferenciar_maiusculas(self):
        casos = {
            "drone": self.drone,
            "DRONE": self.drone,
            "dro-1": self.drone,
            "câmera": self.camera,
            "Cam-1": self.camera,
        }
        for busca, esperado in casos.items():
            with self.subTest(busca=busca):
                resposta = self.lista(busca)

                outro = self.camera if esperado == self.drone else self.drone
                self.assertTrue(self.mostra(resposta, esperado))
                self.assertFalse(self.mostra(resposta, outro))
                self.assertContains(resposta, f'value="{busca}"')

    def test_em_manutencao_some_da_lista_e_volta_depois_de_liberado(self):
        manutencao = Manutencao.abrir(self.camera, "Lente riscada", self.gestor)

        em_aberto = self.lista()
        manutencao.liberar(self.gestor)
        liberado = self.lista()

        self.assertFalse(self.mostra(em_aberto, self.camera))
        self.assertTrue(self.mostra(em_aberto, self.drone))
        self.assertContains(em_aberto, "Lente riscada")
        self.assertTrue(self.mostra(liberado, self.camera))

    def test_busca_sem_resultado_mostra_a_mensagem(self):
        resposta = self.lista("projetor")

        self.assertContains(resposta, "Nenhum equipamento encontrado.")
        self.assertFalse(self.mostra(resposta, self.camera))
        self.assertFalse(self.mostra(resposta, self.drone))

    def test_todos_em_manutencao_mostra_a_mensagem(self):
        Manutencao.abrir(self.camera, "Lente riscada", self.gestor)
        Manutencao.abrir(self.drone, "Hélice quebrada", self.gestor)

        resposta = self.lista()

        self.assertContains(resposta, "Nenhum equipamento encontrado.")

    def test_outros_perfis_continuam_com_403_e_o_banco_nao_muda(self):
        solicitante = Usuario.objects.create_user(username="ana")
        admin = Usuario.objects.create_user(
            username="adm", tipo=Usuario.Tipo.ADMINISTRADOR
        )
        for usuario in (solicitante, admin):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)

                resposta = self.client.get(self.url, {"busca": "cam"})

                self.assertEqual(resposta.status_code, 403)
                self.assertFalse(Manutencao.objects.exists())
                self.assertEqual(Equipamento.objects.count(), 2)
