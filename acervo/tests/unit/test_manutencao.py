from datetime import timedelta

from django.core.exceptions import ValidationError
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


class ManutencaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.gestor = Usuario.objects.create_user(
            username="gestor", tipo=Usuario.Tipo.GESTOR
        )
        cls.solicitante = Usuario.objects.create_user(username="ana")
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        cls.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )
        cls.hoje = timezone.localdate()

    def emprestimo(self):
        return Emprestimo.objects.create(
            solicitante=self.solicitante,
            equipamento=self.camera,
            data_retirada_prevista=self.hoje - timedelta(days=1),
            data_devolucao_prevista=self.hoje + timedelta(days=1),
            status=Emprestimo.Status.EM_ANDAMENTO,
        )

    def test_abre_registro_proprio_e_item_indisponivel(self):
        manutencao = Manutencao.abrir(self.camera, "Limpeza", self.gestor)

        self.assertIsNone(manutencao.data_fim)
        self.assertEqual(manutencao.registrado_por, self.gestor)
        self.assertIsNone(manutencao.devolucao)
        self.assertFalse(
            Equipamento.objects.disponiveis(self.hoje, self.hoje)
            .filter(pk=self.camera.pk)
            .exists()
        )

    def test_nao_abre_duas_manutencoes_simultaneas(self):
        anterior = Manutencao.abrir(self.camera, "Primeiro reparo", self.gestor)

        with self.assertRaisesMessage(
            ValidationError, "já possui uma manutenção em aberto"
        ):
            Manutencao.abrir(self.camera, "Outro reparo", self.gestor)

        self.assertEqual(Manutencao.objects.filter(equipamento=self.camera).count(), 1)
        self.assertIsNone(anterior.data_fim)

    def test_libera_e_item_volta_a_disponibilidade(self):
        manutencao = Manutencao.abrir(self.camera, "Reparo", self.gestor)

        manutencao.liberar(self.gestor)

        manutencao.refresh_from_db()
        self.assertIsNotNone(manutencao.data_fim)
        self.assertEqual(manutencao.liberado_por, self.gestor)
        self.assertTrue(
            Equipamento.objects.disponiveis(self.hoje, self.hoje)
            .filter(pk=self.camera.pk)
            .exists()
        )

    def test_nao_libera_manutencao_encerrada(self):
        manutencao = Manutencao.abrir(self.camera, "Reparo", self.gestor)
        manutencao.liberar(self.gestor)
        data_fim = manutencao.data_fim

        with self.assertRaisesMessage(ValidationError, "já foi encerrada"):
            manutencao.liberar(self.gestor)

        manutencao.refresh_from_db()
        self.assertEqual(manutencao.data_fim, data_fim)

    def test_periodos_anteriores_sao_preservados(self):
        primeira = Manutencao.abrir(self.camera, "Primeiro período", self.gestor)
        primeira.liberar(self.gestor)
        segunda = Manutencao.abrir(self.camera, "Segundo período", self.gestor)

        self.assertEqual(Manutencao.objects.filter(equipamento=self.camera).count(), 2)
        self.assertIsNotNone(primeira.data_fim)
        self.assertIsNone(segunda.data_fim)

    def test_manutencao_vinculada_a_devolucao_continua_suportada(self):
        emprestimo = self.emprestimo()
        devolucao = Devolucao.objects.create(
            emprestimo=emprestimo,
            condicao=Devolucao.Condicao.DANIFICADO,
            recebido_por=self.gestor,
        )

        manutencao = Manutencao.objects.create(
            equipamento=self.camera,
            devolucao=devolucao,
            motivo="Danificado",
            registrado_por=self.gestor,
        )

        self.assertEqual(devolucao.manutencao, manutencao)
        self.assertTrue(devolucao.precisa_manutencao)

    def test_sem_manutencao_aberta_tira_so_quem_esta_em_manutencao(self):
        drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=self.camera.categoria
        )
        manutencao = Manutencao.abrir(self.camera, "Lente riscada", self.gestor)

        em_aberto = list(Equipamento.objects.sem_manutencao_aberta())
        manutencao.liberar(self.gestor)
        liberado = list(Equipamento.objects.sem_manutencao_aberta().order_by("nome"))

        self.assertEqual(em_aberto, [drone])
        self.assertEqual(liberado, [self.camera, drone])

    def test_busca_por_nome_ou_codigo_sem_diferenciar_maiusculas(self):
        drone = Equipamento.objects.create(
            nome="Drone de inspeção",
            codigo_patrimonio="DRO-1",
            categoria=self.camera.categoria,
        )
        casos = {
            "drone": [drone],
            "DRONE DE": [drone],
            "dro-1": [drone],
            "câmera": [self.camera],
            "cam-1": [self.camera],
            "-1": [self.camera, drone],
            "projetor": [],
        }
        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                encontrados = Equipamento.objects.busca(texto).order_by("nome")

                self.assertEqual(list(encontrados), esperado)
