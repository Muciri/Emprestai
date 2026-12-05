from datetime import datetime, time, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario


class RelatorioIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = Usuario.objects.create_user(
            username="admin", tipo=Usuario.Tipo.ADMINISTRADOR
        )
        cls.solicitante = Usuario.objects.create_user(username="ana")
        cls.gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        cls.cameras = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        cls.drones = Categoria.objects.create(
            nome="Drones", prazo_maximo_dias=7, limite_itens=2
        )
        cls.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=cls.cameras
        )
        cls.drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=cls.drones
        )
        cls.hoje = timezone.localdate()

    def emprestimo(self, equipamento, status, devolucao, entrega=None):
        return Emprestimo.objects.create(
            solicitante=self.solicitante,
            equipamento=equipamento,
            data_retirada_prevista=devolucao - timedelta(days=3),
            data_devolucao_prevista=devolucao,
            data_entrega=entrega,
            status=status,
        )

    def test_admin_ve_atrasos_mais_usados_e_categorias(self):
        atrasado = self.emprestimo(
            self.camera,
            Emprestimo.Status.EM_ANDAMENTO,
            self.hoje - timedelta(days=3),
        )
        entrega = timezone.make_aware(datetime.combine(self.hoje, time(9)))
        self.emprestimo(self.camera, Emprestimo.Status.DEVOLVIDO, self.hoje, entrega)
        self.client.force_login(self.admin)

        resposta = self.client.get(reverse("relatorio"))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, str(atrasado.solicitante))
        self.assertContains(resposta, "Câmera (CAM-1)")
        self.assertContains(resposta, "3")
        self.assertContains(resposta, "Equipamentos mais usados")
        self.assertContains(resposta, "Todas")
        self.assertContains(resposta, "Câmeras")
        self.assertContains(resposta, "Drones")

    def test_filtros_aplicam_as_duas_secoes(self):
        atrasado_camera = self.emprestimo(
            self.camera,
            Emprestimo.Status.EM_ANDAMENTO,
            self.hoje - timedelta(days=2),
        )
        self.emprestimo(
            self.drone,
            Emprestimo.Status.EM_ANDAMENTO,
            self.hoje - timedelta(days=2),
        )
        entrega = timezone.make_aware(datetime.combine(self.hoje, time(11)))
        self.emprestimo(self.camera, Emprestimo.Status.DEVOLVIDO, self.hoje, entrega)
        self.emprestimo(self.drone, Emprestimo.Status.DEVOLVIDO, self.hoje, entrega)
        self.client.force_login(self.admin)

        resposta = self.client.get(
            reverse("relatorio"),
            {
                "categoria": self.cameras.pk,
                "inicio": (self.hoje - timedelta(days=3)).isoformat(),
                "fim": self.hoje.isoformat(),
            },
        )

        self.assertEqual(resposta.status_code, 200)
        atrasos = list(resposta.context["atrasados"])
        self.assertEqual([item.pk for item in atrasos], [atrasado_camera.pk])
        usados = list(resposta.context["mais_usados"])
        self.assertEqual(len(usados), 1)
        self.assertEqual(usados[0]["pk"], self.camera.pk)

    def test_categoria_invalida_mostra_erro_e_nao_consulta_resultados(self):
        self.client.force_login(self.admin)

        resposta = self.client.get(reverse("relatorio"), {"categoria": "9999"})

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Faça uma escolha válida")
        self.assertEqual(list(resposta.context["atrasados"]), [])
        self.assertEqual(list(resposta.context["mais_usados"]), [])

    def test_periodo_invalido_mostra_erro_e_nao_consulta_resultados(self):
        self.client.force_login(self.admin)

        resposta = self.client.get(
            reverse("relatorio"),
            {"inicio": "2026-12-10", "fim": "2026-12-01"},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(
            resposta, "A data final não pode ser antes da data inicial."
        )
        self.assertEqual(list(resposta.context["atrasados"]), [])
        self.assertEqual(list(resposta.context["mais_usados"]), [])

    def test_data_invalida_exibe_erro_de_formulario(self):
        self.client.force_login(self.admin)

        resposta = self.client.get(reverse("relatorio"), {"inicio": "ontem"})

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Informe uma data válida.")
        self.assertEqual(list(resposta.context["mais_usados"]), [])

    def test_solicitante_e_gestor_recebem_403_sem_alterar_banco(self):
        for usuario in (self.solicitante, self.gestor):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)
                resposta = self.client.get(reverse("relatorio"))
                self.assertEqual(resposta.status_code, 403)
                self.assertEqual(Emprestimo.objects.count(), 0)
                self.assertEqual(Equipamento.objects.count(), 2)

    def test_get_nao_altera_banco(self):
        self.client.force_login(self.admin)
        antes = (
            Categoria.objects.count(),
            Equipamento.objects.count(),
            Emprestimo.objects.count(),
        )

        resposta = self.client.get(reverse("relatorio"), {"categoria": self.cameras.pk})

        depois = (
            Categoria.objects.count(),
            Equipamento.objects.count(),
            Emprestimo.objects.count(),
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(depois, antes)

    def test_anonimo_e_redirecionado_para_login(self):
        url = reverse("relatorio")

        resposta = self.client.get(url)

        self.assertRedirects(resposta, f"/entrar/?next={url}")
        self.assertEqual(Emprestimo.objects.count(), 0)
