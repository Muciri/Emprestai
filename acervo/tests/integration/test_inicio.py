import re
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from acervo.models import Categoria, Emprestimo, Equipamento, Manutencao, Usuario

Status = Emprestimo.Status
CARTAO = re.compile(
    r'<a href="(?P<url>[^"]+)"(?P<atrasado> class="atrasado")?>\s*'
    r'<span class="resumo-numero">(?P<numero>\d+)</span>\s*'
    r'<span class="resumo-rotulo">(?P<rotulo>[^<]+)</span>'
)


class InicioTests(TestCase):
    def setUp(self):
        self.ana = Usuario.objects.create_user(username="ana")
        self.bia = Usuario.objects.create_user(username="bia")
        self.gestor = Usuario.objects.create_user(
            username="gil", tipo=Usuario.Tipo.GESTOR
        )
        self.admin = Usuario.objects.create_user(
            username="adm", tipo=Usuario.Tipo.ADMINISTRADOR
        )
        categoria = Categoria.objects.create(
            nome="Câmeras", prazo_maximo_dias=7, limite_itens=5
        )
        self.camera = Equipamento.objects.create(
            nome="Câmera", codigo_patrimonio="CAM-1", categoria=categoria
        )
        drone = Equipamento.objects.create(
            nome="Drone", codigo_patrimonio="DRO-1", categoria=categoria
        )
        projetor = Equipamento.objects.create(
            nome="Projetor", codigo_patrimonio="PROJ-1", categoria=categoria
        )
        self.hoje = timezone.localdate()

        # ana: dois com ela (um em atraso), um pendente, um aprovado e três encerrados
        self.emprestimo(self.ana, Status.EM_ANDAMENTO)
        self.emprestimo(self.ana, Status.EM_ANDAMENTO, atrasado=True)
        self.emprestimo(self.ana, Status.PENDENTE)
        self.emprestimo(self.ana, Status.APROVADO)
        self.emprestimo(self.ana, Status.DEVOLVIDO)
        self.emprestimo(self.ana, Status.CANCELADO)
        self.emprestimo(self.ana, Status.NEGADO)
        # bia: um em atraso, dois pendentes e um aprovado, que não contam para ana
        self.emprestimo(self.bia, Status.EM_ANDAMENTO, atrasado=True)
        self.emprestimo(self.bia, Status.PENDENTE)
        self.emprestimo(self.bia, Status.PENDENTE)
        self.emprestimo(self.bia, Status.APROVADO)
        # uma manutenção aberta e uma já liberada
        Manutencao.abrir(drone, "Hélice quebrada", self.gestor)
        Manutencao.abrir(projetor, "Lâmpada fraca", self.gestor).liberar(self.gestor)

    def emprestimo(self, solicitante, status, atrasado=False):
        devolucao = self.hoje + timedelta(days=-1 if atrasado else 3)
        return Emprestimo.objects.create(
            solicitante=solicitante,
            equipamento=self.camera,
            data_retirada_prevista=devolucao - timedelta(days=2),
            data_devolucao_prevista=devolucao,
            status=status,
        )

    def cartoes(self, usuario):
        self.client.force_login(usuario)
        resposta = self.client.get(reverse("inicio"))
        self.assertEqual(resposta.status_code, 200)
        cartoes = {
            cartao["rotulo"]: (
                int(cartao["numero"]),
                cartao["url"],
                bool(cartao["atrasado"]),
            )
            for cartao in CARTAO.finditer(resposta.content.decode())
        }
        return resposta, cartoes

    def test_solicitante_ve_so_os_proprios_numeros(self):
        meus = reverse("meus_emprestimos")

        resposta, cartoes = self.cartoes(self.ana)

        self.assertEqual(
            cartoes,
            {
                "Com você agora": (2, meus, False),
                "Em atraso": (1, meus, True),
                "Aguardando decisão": (1, meus, False),
                "Aprovados, aguardando retirada": (1, meus, False),
            },
        )
        self.assertContains(
            resposta, f'<form method="get" action="{reverse("disponiveis")}">'
        )
        self.assertContains(resposta, "Pedir um equipamento")

    def test_gestor_ve_os_numeros_do_acervo(self):
        resposta, cartoes = self.cartoes(self.gestor)

        self.assertEqual(
            cartoes,
            {
                "Pedidos pendentes": (3, reverse("pedidos_pendentes"), False),
                "Entregas a fazer": (2, reverse("emprestimos_aprovados"), False),
                "Devoluções em andamento": (
                    3,
                    reverse("emprestimos_em_andamento"),
                    False,
                ),
                "Em atraso": (2, reverse("emprestimos_em_andamento"), True),
                "Equipamentos em manutenção": (1, reverse("manutencoes"), False),
            },
        )
        self.assertNotContains(resposta, "Pedir um equipamento")

    def test_administrador_ve_os_atrasos_e_as_categorias(self):
        Categoria.objects.create(nome="Drones", prazo_maximo_dias=2, limite_itens=1)
        Categoria.objects.create(nome="Notebooks", prazo_maximo_dias=5, limite_itens=1)

        resposta, cartoes = self.cartoes(self.admin)

        self.assertEqual(
            cartoes,
            {
                "Empréstimos em atraso": (2, reverse("relatorio"), True),
                "Categorias cadastradas": (3, reverse("categorias"), False),
            },
        )
        # cada tela aparece só no menu e no cartão, sem a lista de atalhos repetida
        self.assertNotContains(resposta, 'class="atalhos"')
        self.assertContains(resposta, f'href="{reverse("categorias")}"', count=2)
        self.assertContains(resposta, f'href="{reverse("relatorio")}"', count=2)
        self.assertNotContains(resposta, "Pedir um equipamento")

    def test_sem_atraso_nao_ha_destaque(self):
        Emprestimo.objects.atrasados().update(status=Status.DEVOLVIDO)
        rotulos_de_atraso = {
            self.ana: "Em atraso",
            self.gestor: "Em atraso",
            self.admin: "Empréstimos em atraso",
        }
        for usuario, rotulo in rotulos_de_atraso.items():
            with self.subTest(perfil=usuario.tipo):
                resposta, cartoes = self.cartoes(usuario)

                numero, _, atrasado = cartoes[rotulo]
                self.assertEqual(numero, 0)
                self.assertFalse(atrasado)
                self.assertNotContains(resposta, 'class="atrasado"')

    def test_anonimo_vai_para_o_login(self):
        resposta = self.client.get(reverse("inicio"))

        self.assertRedirects(resposta, f"{reverse('entrar')}?next={reverse('inicio')}")
