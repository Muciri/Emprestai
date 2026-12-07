from html.parser import HTMLParser
from io import StringIO
from pathlib import Path

from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from acervo.models import Equipamento, Usuario

LINK_DO_CSS = '<link rel="stylesheet" href="/static/acervo/estilo.css">'


class LeitorDeTabelas(HTMLParser):
    """Guarda, para cada tabela, os títulos das colunas e o data-label de cada célula."""

    def __init__(self):
        super().__init__()
        self.tabelas = []
        self.titulo = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self.tabelas.append({"colunas": [], "celulas": []})
        elif tag == "tr":
            self.coluna = 0
        elif tag == "th":
            self.titulo = ""
        elif tag == "td" and "colspan" not in attrs:
            self.tabelas[-1]["celulas"].append((self.coluna, attrs.get("data-label")))
            self.coluna += 1

    def handle_data(self, data):
        if self.titulo is not None:
            self.titulo += data

    def handle_endtag(self, tag):
        if tag == "th":
            self.tabelas[-1]["colunas"].append(self.titulo.strip())
            self.titulo = None


class EstiloTests(TestCase):
    def setUp(self):
        self.solicitante = Usuario.objects.create_user(
            username="ana",
            password="senha-de-teste",
            tipo=Usuario.Tipo.SOLICITANTE,
        )

    def confere_estilo(self, resposta, status_code=200):
        self.assertContains(resposta, LINK_DO_CSS, status_code=status_code)
        self.assertNotContains(resposta, "<style", status_code=status_code)

    def test_staticfiles_encontra_o_css_com_os_estados(self):
        caminho = finders.find("acervo/estilo.css")

        self.assertIsNotNone(caminho)
        css = Path(caminho).read_text(encoding="utf-8")
        for seletor in [".atrasado", ".success", ".error", ".warning", ".info"]:
            with self.subTest(seletor=seletor):
                self.assertIn(seletor, css)

    def test_login_usa_o_css(self):
        self.confere_estilo(self.client.get(reverse("entrar")))

    def test_inicio_usa_o_css(self):
        self.client.force_login(self.solicitante)

        self.confere_estilo(self.client.get(reverse("inicio")))

    def test_pagina_403_usa_o_css(self):
        self.client.force_login(self.solicitante)

        resposta = self.client.get(reverse("categorias"))

        self.confere_estilo(resposta, status_code=403)
        self.assertContains(resposta, "Acesso negado", status_code=403)

    def test_menu_destaca_a_pagina_atual(self):
        self.client.force_login(self.solicitante)

        resposta = self.client.get(reverse("meus_emprestimos"))

        self.assertContains(
            resposta,
            f'<a href="{reverse("meus_emprestimos")}" aria-current="page">',
        )
        self.assertContains(resposta, 'aria-current="page"', count=1)


class CartoesNoCelularTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("carregar_dados_iniciais", stdout=StringIO())

    def test_cada_celula_tem_o_nome_da_coluna(self):
        drone = Equipamento.objects.get(codigo_patrimonio="DRO-002")
        paginas = [
            ("demo_solicitante", reverse("disponiveis")),
            ("demo_solicitante", reverse("meus_emprestimos")),
            ("demo_gestor", reverse("pedidos_pendentes")),
            ("demo_gestor", reverse("emprestimos_aprovados")),
            ("demo_gestor", reverse("emprestimos_em_andamento")),
            ("demo_gestor", reverse("manutencoes")),
            ("demo_gestor", reverse("historico_manutencao", args=[drone.pk])),
            ("demo_gestor", reverse("equipamentos")),
            ("demo_admin", reverse("categorias")),
            ("demo_admin", reverse("relatorio")),
        ]
        for usuario, url in paginas:
            with self.subTest(url=url):
                self.client.force_login(Usuario.objects.get(username=usuario))
                leitor = LeitorDeTabelas()
                leitor.feed(self.client.get(url).content.decode())

                self.assertTrue(leitor.tabelas)
                for tabela in leitor.tabelas:
                    self.assertTrue(tabela["celulas"])
                    for coluna, rotulo in tabela["celulas"]:
                        self.assertEqual(rotulo, tabela["colunas"][coluna])
