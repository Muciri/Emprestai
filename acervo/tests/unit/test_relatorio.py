from datetime import datetime, time, timedelta

from django.test import TestCase
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Usuario


class RelatorioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = Usuario.objects.create_user(username="ana")
        cls.cameras = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=2
        )
        cls.drones = Categoria.objects.create(
            nome="Drones", prazo_maximo_dias=7, limite_itens=2
        )
        cls.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=cls.cameras
        )
        cls.camera_b = Equipamento.objects.create(
            nome="Câmera B", codigo_patrimonio="CAM-2", categoria=cls.cameras
        )
        cls.drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=cls.drones
        )

    def emprestimo(self, equipamento, status, devolucao, entrega=None):
        return Emprestimo.objects.create(
            solicitante=self.usuario,
            equipamento=equipamento,
            data_retirada_prevista=devolucao - timedelta(days=3),
            data_devolucao_prevista=devolucao,
            data_entrega=entrega,
            status=status,
        )

    def test_atrasados_respeitam_data_prevista_categoria_e_dias(self):
        hoje = timezone.localdate()
        atrasado = self.emprestimo(
            self.camera, Emprestimo.Status.EM_ANDAMENTO, hoje - timedelta(days=4)
        )
        hoje_mesmo = self.emprestimo(
            self.camera_b, Emprestimo.Status.EM_ANDAMENTO, hoje
        )
        futuro = self.emprestimo(
            self.drone, Emprestimo.Status.EM_ANDAMENTO, hoje + timedelta(days=1)
        )

        resultado = Emprestimo.objects.atrasados_no_periodo(
            hoje - timedelta(days=5), hoje, self.cameras
        )

        self.assertEqual(list(resultado), [atrasado])
        self.assertEqual(atrasado.dias_atraso, 4)
        self.assertNotIn(hoje_mesmo, resultado)
        self.assertNotIn(futuro, resultado)

    def test_atrasos_podem_ser_filtrados_por_qualquer_borda_de_data(self):
        hoje = timezone.localdate()
        cedo = self.emprestimo(
            self.camera, Emprestimo.Status.EM_ANDAMENTO, hoje - timedelta(days=8)
        )
        dentro = self.emprestimo(
            self.camera_b, Emprestimo.Status.EM_ANDAMENTO, hoje - timedelta(days=3)
        )

        resultado = Emprestimo.objects.atrasados_no_periodo(
            inicio=hoje - timedelta(days=5), fim=hoje - timedelta(days=1)
        )

        self.assertEqual(list(resultado), [dentro])
        self.assertNotIn(cedo, resultado)

    def test_dias_de_atraso_usa_data_local_atual(self):
        hoje = timezone.localdate()
        emprestimo = self.emprestimo(
            self.camera,
            Emprestimo.Status.EM_ANDAMENTO,
            hoje - timedelta(days=6),
        )

        self.assertEqual(
            emprestimo.dias_atraso, (hoje - emprestimo.data_devolucao_prevista).days
        )

    def test_mais_usados_conta_entregues_e_aplica_filtros(self):
        hoje = timezone.localdate()
        data_no_periodo = timezone.make_aware(datetime.combine(hoje, time(10)))
        data_fora = timezone.make_aware(
            datetime.combine(hoje - timedelta(days=30), time(10))
        )
        self.emprestimo(
            self.camera, Emprestimo.Status.EM_ANDAMENTO, hoje, data_no_periodo
        )
        self.emprestimo(self.camera, Emprestimo.Status.DEVOLVIDO, hoje, data_no_periodo)
        self.emprestimo(self.camera, Emprestimo.Status.DEVOLVIDO, hoje, data_fora)
        self.emprestimo(
            self.camera_b, Emprestimo.Status.PENDENTE, hoje, data_no_periodo
        )
        self.emprestimo(self.camera_b, Emprestimo.Status.NEGADO, hoje, data_no_periodo)
        self.emprestimo(
            self.camera_b, Emprestimo.Status.CANCELADO, hoje, data_no_periodo
        )
        self.emprestimo(self.drone, Emprestimo.Status.APROVADO, hoje, None)

        resultado = list(Equipamento.objects.mais_usados(hoje, hoje, self.cameras))

        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["pk"], self.camera.pk)
        self.assertEqual(resultado[0]["quantidade_emprestimos"], 2)
        self.assertEqual(resultado[0]["categoria__nome"], "Câmeras")

    def test_empate_tem_ordenacao_deterministica_e_itens_sem_uso_sao_omitidos(self):
        hoje = timezone.localdate()
        entregue = timezone.make_aware(datetime.combine(hoje, time(9)))
        self.emprestimo(self.camera_b, Emprestimo.Status.DEVOLVIDO, hoje, entregue)
        self.emprestimo(self.camera, Emprestimo.Status.DEVOLVIDO, hoje, entregue)

        resultado = list(Equipamento.objects.mais_usados(hoje, hoje))

        self.assertEqual(
            [item["pk"] for item in resultado], [self.camera.pk, self.camera_b.pk]
        )
        self.assertEqual([item["quantidade_emprestimos"] for item in resultado], [1, 1])
        self.assertNotIn(self.drone.pk, [item["pk"] for item in resultado])

    def test_sem_periodo_considera_todos_os_entregues(self):
        hoje = timezone.localdate()
        data_entrega = timezone.make_aware(datetime.combine(hoje, time(9)))
        self.emprestimo(self.camera, Emprestimo.Status.DEVOLVIDO, hoje, data_entrega)

        resultado = list(Equipamento.objects.mais_usados())

        self.assertEqual(resultado[0]["quantidade_emprestimos"], 1)
