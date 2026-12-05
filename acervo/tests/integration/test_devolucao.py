from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import (
    Categoria,
    Devolucao,
    Emprestimo,
    Equipamento,
    Manutencao,
    Usuario,
)


class DevolucaoIntegrationTests(TestCase):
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
        cls.hoje = timezone.localdate()

    def emprestimo(self, status=Emprestimo.Status.EM_ANDAMENTO, devolucao=None):
        devolucao = devolucao or self.hoje + timedelta(days=2)
        return Emprestimo.objects.create(
            solicitante=self.solicitante,
            equipamento=self.camera,
            data_retirada_prevista=self.hoje - timedelta(days=1),
            data_devolucao_prevista=devolucao,
            data_entrega=timezone.now(),
            status=status,
        )

    def url_devolucao(self, emprestimo):
        return reverse("registrar_devolucao", args=[emprestimo.pk])

    def test_gestor_registra_devolucao_danificada_e_cria_manutencao(self):
        emprestimo = self.emprestimo()
        self.client.force_login(self.gestor)

        resposta = self.client.post(
            self.url_devolucao(emprestimo),
            {"condicao": Devolucao.Condicao.DANIFICADO, "observacoes": "Tela trincada"},
            follow=True,
        )

        self.assertRedirects(resposta, reverse("emprestimos_em_andamento"))
        self.assertContains(resposta, "Devolução de Câmera (CAM-1) registrada.")
        emprestimo.refresh_from_db()
        devolucao = Devolucao.objects.get(emprestimo=emprestimo)
        manutencao = Manutencao.objects.get(devolucao=devolucao)
        self.assertEqual(emprestimo.status, Emprestimo.Status.DEVOLVIDO)
        self.assertEqual(devolucao.recebido_por, self.gestor)
        self.assertIsNone(manutencao.data_fim)
        self.assertEqual(manutencao.registrado_por, self.gestor)

    def test_formulario_invalido_nao_muda_o_banco(self):
        emprestimo = self.emprestimo()
        self.client.force_login(self.gestor)

        resposta = self.client.post(
            self.url_devolucao(emprestimo), {"observacoes": "Sem condição"}
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Este campo é obrigatório.")
        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Emprestimo.Status.EM_ANDAMENTO)
        self.assertFalse(Devolucao.objects.filter(emprestimo=emprestimo).exists())
        self.assertFalse(Manutencao.objects.exists())

    def test_status_invalido_exibe_erro_e_nao_cria_registro(self):
        emprestimo = self.emprestimo(Emprestimo.Status.DEVOLVIDO)
        self.client.force_login(self.gestor)

        resposta = self.client.post(
            self.url_devolucao(emprestimo), {"condicao": Devolucao.Condicao.BOM}
        )

        self.assertContains(
            resposta, "Só empréstimos em andamento podem ter a devolução registrada."
        )
        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Emprestimo.Status.DEVOLVIDO)
        self.assertFalse(Devolucao.objects.filter(emprestimo=emprestimo).exists())

    def test_dupla_devolucao_exibe_erro_sem_criar_novo_registro(self):
        emprestimo = self.emprestimo()
        self.client.force_login(self.gestor)
        self.client.post(
            self.url_devolucao(emprestimo), {"condicao": Devolucao.Condicao.BOM}
        )

        resposta = self.client.post(
            self.url_devolucao(emprestimo), {"condicao": Devolucao.Condicao.BOM}
        )

        self.assertContains(
            resposta, "Só empréstimos em andamento podem ter a devolução registrada."
        )
        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Emprestimo.Status.DEVOLVIDO)
        self.assertEqual(Devolucao.objects.filter(emprestimo=emprestimo).count(), 1)

    def test_solicitante_e_administrador_recebem_403_sem_mudar_banco(self):
        emprestimo = self.emprestimo()
        for usuario in (self.solicitante, self.admin):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)
                lista = self.client.get(reverse("emprestimos_em_andamento"))
                resposta = self.client.post(
                    self.url_devolucao(emprestimo),
                    {"condicao": Devolucao.Condicao.BOM},
                )
                self.assertEqual(lista.status_code, 403)
                self.assertEqual(resposta.status_code, 403)
                emprestimo.refresh_from_db()
                self.assertEqual(emprestimo.status, Emprestimo.Status.EM_ANDAMENTO)
                self.assertFalse(
                    Devolucao.objects.filter(emprestimo=emprestimo).exists()
                )

    def test_id_inexistente_retorna_404(self):
        self.client.force_login(self.gestor)

        resposta = self.client.get(reverse("registrar_devolucao", args=[9999]))

        self.assertEqual(resposta.status_code, 404)

    def test_anonimo_e_redirecionado_para_login(self):
        emprestimo = self.emprestimo()
        url = self.url_devolucao(emprestimo)

        resposta = self.client.get(url)

        self.assertRedirects(resposta, f"/entrar/?next={url}")
        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Emprestimo.Status.EM_ANDAMENTO)
        self.assertFalse(Devolucao.objects.filter(emprestimo=emprestimo).exists())

    def test_lista_mostra_atrasado_destacado(self):
        vencimento = self.hoje - timedelta(days=1)
        emprestimo = self.emprestimo(devolucao=vencimento)
        self.client.force_login(self.gestor)

        resposta = self.client.get(reverse("emprestimos_em_andamento"))

        self.assertContains(resposta, '<tr class="atrasado">')
        self.assertContains(resposta, "Registrar devolução")
        self.assertContains(resposta, emprestimo.equipamento.codigo_patrimonio)

    def test_devolucao_bom_estado_nao_cria_manutencao(self):
        emprestimo = self.emprestimo()
        self.client.force_login(self.gestor)

        resposta = self.client.post(
            self.url_devolucao(emprestimo), {"condicao": Devolucao.Condicao.BOM}
        )

        self.assertEqual(resposta.status_code, 302)
        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, Emprestimo.Status.DEVOLVIDO)
        self.assertFalse(Manutencao.objects.exists())
