from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from acervo.models import (
    Categoria,
    Devolucao,
    Emprestimo,
    Equipamento,
    Manutencao,
    Usuario,
)


class DadosIniciaisTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("carregar_dados_iniciais")

    def test_cria_volume_de_categorias_e_equipamentos(self):
        self.assertEqual(Categoria.objects.count(), 4)
        self.assertEqual(Equipamento.objects.count(), 11)
        self.assertEqual(
            set(Categoria.objects.values_list("nome", flat=True)),
            {"Câmeras", "Notebooks", "Projetores", "Drones"},
        )
        self.assertEqual(Usuario.objects.count(), 4)
        self.assertTrue(
            Equipamento.objects.get(codigo_patrimonio="CAM-004").fora_de_uso
        )
        self.assertTrue(
            Equipamento.objects.get(codigo_patrimonio="DRO-002")
            .manutencoes.filter(data_fim__isnull=True)
            .exists()
        )
        encerrada = Manutencao.objects.get(equipamento__codigo_patrimonio="CAM-003")
        self.assertIsNotNone(encerrada.data_fim)
        self.assertLess(encerrada.data_inicio, encerrada.data_fim)
        self.assertEqual(encerrada.liberado_por.username, "demo_gestor")
        historicos = Emprestimo.objects.filter(status=Emprestimo.Status.DEVOLVIDO)
        for emprestimo in historicos:
            self.assertEqual(
                emprestimo.devolucao.data_devolucao.date(),
                emprestimo.data_devolucao_prevista,
            )

    def test_cenario_reproduz_recusas_das_historias_2_5_e_6(self):
        solicitante = Usuario.objects.get(username="demo_solicitante")
        atrasado = Usuario.objects.get(username="demo_atrasado")
        gestor = Usuario.objects.get(username="demo_gestor")
        hoje = timezone.localdate()

        equipamento_reservado = Equipamento.objects.get(codigo_patrimonio="CAM-001")
        pedido_conflitante = Emprestimo(
            solicitante=solicitante,
            equipamento=equipamento_reservado,
            data_retirada_prevista=hoje + timedelta(days=3),
            data_devolucao_prevista=hoje + timedelta(days=4),
        )
        with self.assertRaises(ValidationError):
            pedido_conflitante.full_clean()

        pedido_pendente = Emprestimo.objects.get(
            solicitante=atrasado,
            status=Emprestimo.Status.PENDENTE,
        )
        with self.assertRaisesMessage(ValidationError, "Notebook de campo"):
            pedido_pendente.aprovar(gestor)
        pedido_pendente.refresh_from_db()
        self.assertEqual(pedido_pendente.status, Emprestimo.Status.PENDENTE)

        notebook_aprovado = Emprestimo.objects.get(
            solicitante=solicitante,
            equipamento__codigo_patrimonio="NB-003",
            status=Emprestimo.Status.APROVADO,
        )
        with self.assertRaisesMessage(ValidationError, "limite de 1 itens"):
            notebook_aprovado.registrar_entrega()
        notebook_aprovado.refresh_from_db()
        self.assertEqual(notebook_aprovado.status, Emprestimo.Status.APROVADO)
        self.assertIsNone(notebook_aprovado.data_entrega)

    def test_fluxo_sem_recusa_aprova_camera_entrega_e_devolve_projetor(self):
        solicitante = Usuario.objects.get(username="demo_solicitante")
        gestor = Usuario.objects.get(username="demo_gestor")
        camera = Emprestimo.objects.get(
            solicitante=solicitante,
            equipamento__codigo_patrimonio="CAM-002",
            status=Emprestimo.Status.PENDENTE,
        )
        projetor = Emprestimo.objects.get(
            solicitante=solicitante,
            equipamento__codigo_patrimonio="PROJ-001",
            status=Emprestimo.Status.APROVADO,
        )

        camera.aprovar(gestor)
        projetor.registrar_entrega()
        devolucao = projetor.registrar_devolucao(gestor, Devolucao.Condicao.BOM)

        self.assertEqual(camera.status, Emprestimo.Status.APROVADO)
        self.assertEqual(projetor.status, Emprestimo.Status.DEVOLVIDO)
        self.assertEqual(devolucao.recebido_por, gestor)

    def test_relatorio_encontra_atrasados_e_uso_historico(self):
        hoje = timezone.localdate()
        atrasados = list(Emprestimo.objects.atrasados_no_periodo())
        usados = list(Equipamento.objects.mais_usados(hoje - timedelta(days=90), hoje))

        self.assertTrue(
            any(item.solicitante.username == "demo_atrasado" for item in atrasados)
        )
        self.assertGreaterEqual(len(usados), 4)
        self.assertGreaterEqual(usados[0]["quantidade_emprestimos"], 2)

    def test_segunda_execucao_nao_duplica_nem_sobrescreve(self):
        totais = (
            Categoria.objects.count(),
            Equipamento.objects.count(),
            Usuario.objects.count(),
            Emprestimo.objects.count(),
            Devolucao.objects.count(),
            Manutencao.objects.count(),
        )
        categoria = Categoria.objects.get(nome="Câmeras")
        categoria.limite_itens = 7
        categoria.save(update_fields=["limite_itens"])
        camera = Equipamento.objects.get(codigo_patrimonio="CAM-001")
        camera.nome = "Nome editado"
        camera.save(update_fields=["nome"])

        call_command("carregar_dados_iniciais")

        self.assertEqual(
            totais,
            (
                Categoria.objects.count(),
                Equipamento.objects.count(),
                Usuario.objects.count(),
                Emprestimo.objects.count(),
                Devolucao.objects.count(),
                Manutencao.objects.count(),
            ),
        )
        categoria.refresh_from_db()
        camera.refresh_from_db()
        self.assertEqual(categoria.limite_itens, 7)
        self.assertEqual(camera.nome, "Nome editado")

    def test_segunda_execucao_no_dia_seguinte_nao_duplica_cenario(self):
        call_command("carregar_dados_iniciais")
        contagens = (
            Emprestimo.objects.count(),
            Devolucao.objects.count(),
            Manutencao.objects.count(),
        )

        with patch(
            "django.utils.timezone.localdate",
            return_value=timezone.localdate() + timedelta(days=1),
        ):
            call_command("carregar_dados_iniciais")

        self.assertEqual(
            contagens,
            (
                Emprestimo.objects.count(),
                Devolucao.objects.count(),
                Manutencao.objects.count(),
            ),
        )
