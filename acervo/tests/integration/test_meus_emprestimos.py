import re
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario

Status = Emprestimo.Status


class MeusEmprestimosTests(TestCase):
    def setUp(self):
        self.ana = Usuario.objects.create_user(username="ana")
        self.bia = Usuario.objects.create_user(username="bia")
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
        self.url = reverse("meus_emprestimos")

    def emprestimo(self, status, equipamento=None, solicitante=None, devolucao=None):
        devolucao = devolucao or self.hoje + timedelta(days=3)
        return Emprestimo.objects.create(
            solicitante=solicitante or self.ana,
            equipamento=equipamento or self.camera,
            data_retirada_prevista=devolucao - timedelta(days=2),
            data_devolucao_prevista=devolucao,
            status=status,
        )

    def cancelar(self, emprestimo, usuario=None):
        self.client.force_login(usuario or self.ana)
        return self.client.post(reverse("cancelar", args=[emprestimo.pk]), follow=True)

    def status(self, emprestimo):
        emprestimo.refresh_from_db()
        return emprestimo.status

    def test_lista_so_os_pedidos_do_solicitante(self):
        devolucao = self.hoje + timedelta(days=3)
        self.emprestimo(Status.PENDENTE, devolucao=devolucao)
        self.emprestimo(Status.PENDENTE, self.drone, self.bia)
        self.client.force_login(self.ana)

        resposta = self.client.get(self.url)

        self.assertContains(resposta, "Câmera (CAM-1)")
        self.assertContains(resposta, f"{devolucao:%d/%m/%Y}")
        self.assertContains(resposta, "Pendente")
        self.assertNotContains(resposta, "Drone (DRO-1)")

    def test_atrasado_aparece_destacado(self):
        self.emprestimo(Status.EM_ANDAMENTO, devolucao=self.hoje - timedelta(days=1))
        self.emprestimo(Status.EM_ANDAMENTO, self.drone)
        self.client.force_login(self.ana)

        resposta = self.client.get(self.url)

        self.assertContains(resposta, '<tr class="atrasado">', count=1)
        self.assertContains(
            resposta, '<td data-label="Situação">Atrasado</td>', count=1
        )
        self.assertContains(
            resposta, '<td data-label="Situação">Em andamento</td>', count=1
        )

    def test_aprovado_mostra_que_aguarda_a_retirada(self):
        for status in Status:
            self.emprestimo(status)
        self.client.force_login(self.ana)

        resposta = self.client.get(self.url)

        self.assertContains(
            resposta,
            '<td data-label="Situação">Aprovado, aguardando retirada</td>',
            count=1,
        )
        for status in Status:
            if status != Status.APROVADO:
                with self.subTest(status=status.label):
                    self.assertContains(
                        resposta,
                        f'<td data-label="Situação">{status.label}</td>',
                        count=1,
                    )

    def test_lista_comeca_pela_retirada_mais_recente(self):
        notebook = Equipamento.objects.create(
            nome="Notebook", codigo_patrimonio="NB-1", categoria=self.camera.categoria
        )
        # como na carga de demonstração: o histórico é criado depois do pedido atual
        self.emprestimo(Status.PENDENTE, devolucao=self.hoje + timedelta(days=10))
        passado = self.hoje - timedelta(days=5)
        self.emprestimo(Status.DEVOLVIDO, self.drone, devolucao=passado)
        self.emprestimo(Status.DEVOLVIDO, notebook, devolucao=passado)
        self.client.force_login(self.ana)

        resposta = self.client.get(self.url)

        equipamentos = re.findall(
            r'<td data-label="Equipamento">(.+?)</td>', resposta.content.decode()
        )
        # com a mesma retirada, o pedido mais novo vem primeiro
        self.assertEqual(
            equipamentos, ["Câmera (CAM-1)", "Notebook (NB-1)", "Drone (DRO-1)"]
        )

    def test_sem_pedidos(self):
        self.client.force_login(self.ana)

        resposta = self.client.get(self.url)

        self.assertContains(resposta, "Você ainda não pediu nenhum equipamento.")

    def test_cancelamento_aceito(self):
        emprestimo = self.emprestimo(Status.APROVADO)

        resposta = self.cancelar(emprestimo)

        self.assertRedirects(resposta, self.url)
        self.assertContains(resposta, "Pedido de Câmera (CAM-1) cancelado.")
        self.assertEqual(self.status(emprestimo), Status.CANCELADO)

    def test_cancelamento_recusado_depois_da_entrega(self):
        emprestimo = self.emprestimo(Status.EM_ANDAMENTO)

        resposta = self.cancelar(emprestimo)

        self.assertContains(
            resposta,
            "O equipamento já foi entregue: este empréstimo só termina com a devolução.",
        )
        self.assertEqual(self.status(emprestimo), Status.EM_ANDAMENTO)

    def test_botao_cancelar_so_quando_pode(self):
        pendente = self.emprestimo(Status.PENDENTE)
        entregue = self.emprestimo(Status.EM_ANDAMENTO, self.drone)
        self.client.force_login(self.ana)

        resposta = self.client.get(self.url)

        self.assertContains(resposta, reverse("cancelar", args=[pendente.pk]))
        self.assertNotContains(resposta, reverse("cancelar", args=[entregue.pk]))

    def test_outro_solicitante_nao_cancela(self):
        emprestimo = self.emprestimo(Status.PENDENTE)

        resposta = self.cancelar(emprestimo, self.bia)

        self.assertEqual(resposta.status_code, 404)
        self.assertEqual(self.status(emprestimo), Status.PENDENTE)

    def test_outros_perfis_nao_acessam(self):
        emprestimo = self.emprestimo(Status.PENDENTE)
        for tipo in (Usuario.Tipo.GESTOR, Usuario.Tipo.ADMINISTRADOR):
            with self.subTest(perfil=tipo):
                usuario = Usuario.objects.create_user(username=tipo, tipo=tipo)
                self.client.force_login(usuario)

                lista = self.client.get(self.url)
                cancelamento = self.cancelar(emprestimo, usuario)

                self.assertEqual(lista.status_code, 403)
                self.assertEqual(cancelamento.status_code, 403)
                self.assertEqual(self.status(emprestimo), Status.PENDENTE)

    def test_cancelar_so_por_post(self):
        emprestimo = self.emprestimo(Status.PENDENTE)
        self.client.force_login(self.ana)

        resposta = self.client.get(reverse("cancelar", args=[emprestimo.pk]))

        self.assertEqual(resposta.status_code, 405)
        self.assertEqual(self.status(emprestimo), Status.PENDENTE)

    def test_anonimo_vai_para_o_login(self):
        emprestimo = self.emprestimo(Status.PENDENTE)
        url = reverse("cancelar", args=[emprestimo.pk])

        resposta = self.client.post(url)

        self.assertRedirects(resposta, f"/entrar/?next={url}")
        self.assertEqual(self.status(emprestimo), Status.PENDENTE)

    def test_menu_mostra_o_link_so_ao_solicitante(self):
        gestor = Usuario.objects.create_user(username="gil", tipo=Usuario.Tipo.GESTOR)
        link = f'href="{self.url}"'
        for usuario, aparece in ((self.ana, True), (gestor, False)):
            with self.subTest(perfil=usuario.tipo):
                self.client.force_login(usuario)
                resposta = self.client.get(reverse("inicio"))
                self.assertEqual(link in resposta.content.decode(), aparece)
