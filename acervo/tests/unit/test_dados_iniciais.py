from django.core.management import call_command
from django.test import TestCase

from acervo.models import Categoria, Equipamento, Usuario


class DadosIniciaisTests(TestCase):
    def test_cria_categorias_e_equipamentos_de_demonstracao(self):
        call_command("carregar_dados_iniciais")

        self.assertEqual(Categoria.objects.count(), 2)
        self.assertEqual(Equipamento.objects.count(), 2)
        camera = Equipamento.objects.get(codigo_patrimonio="DEMO-CAM-001")
        notebook = Equipamento.objects.get(codigo_patrimonio="DEMO-NB-001")
        self.assertEqual(camera.categoria.nome, "Demo Câmeras")
        self.assertEqual(notebook.categoria.nome, "Demo Notebooks")

    def test_cria_contas_de_demonstracao_dos_tres_perfis(self):
        call_command("carregar_dados_iniciais")

        contas = {
            "demo_solicitante": (Usuario.Tipo.SOLICITANTE, "Demo-Solicitante-123!"),
            "demo_gestor": (Usuario.Tipo.GESTOR, "Demo-Gestor-123!"),
            "demo_admin": (Usuario.Tipo.ADMINISTRADOR, "Demo-Admin-123!"),
        }
        self.assertEqual(Usuario.objects.count(), 3)
        for username, (tipo, senha) in contas.items():
            with self.subTest(username=username):
                usuario = Usuario.objects.get(username=username)
                self.assertEqual(usuario.tipo, tipo)
                self.assertTrue(usuario.check_password(senha))

    def test_segunda_execucao_nao_duplica_nem_sobrescreve(self):
        call_command("carregar_dados_iniciais")
        categoria = Categoria.objects.get(nome="Demo Câmeras")
        categoria.limite_itens = 9
        categoria.save()
        equipamento = Equipamento.objects.get(codigo_patrimonio="DEMO-CAM-001")
        equipamento.nome = "Nome ajustado localmente"
        equipamento.save()
        gestor = Usuario.objects.get(username="demo_gestor")
        gestor.tipo = Usuario.Tipo.SOLICITANTE
        gestor.set_password("Senha alterada localmente")
        gestor.save()

        call_command("carregar_dados_iniciais")

        self.assertEqual(Categoria.objects.count(), 2)
        self.assertEqual(Equipamento.objects.count(), 2)
        self.assertEqual(Usuario.objects.count(), 3)
        categoria.refresh_from_db()
        equipamento.refresh_from_db()
        gestor.refresh_from_db()
        self.assertEqual(categoria.limite_itens, 9)
        self.assertEqual(equipamento.nome, "Nome ajustado localmente")
        self.assertEqual(gestor.tipo, Usuario.Tipo.SOLICITANTE)
        self.assertTrue(gestor.check_password("Senha alterada localmente"))
