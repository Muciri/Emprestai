from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase

from acervo.models import Usuario
from acervo.views import perfil


@perfil(Usuario.Tipo.GESTOR, Usuario.Tipo.ADMINISTRADOR)
def view_restrita(request):
    return HttpResponse("ok")


class PerfilTests(SimpleTestCase):
    def acessar(self, usuario):
        requisicao = RequestFactory().get("/restrita/")
        requisicao.user = usuario
        return view_restrita(requisicao)

    def test_anonimo_vai_para_o_login(self):
        resposta = self.acessar(AnonymousUser())

        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(resposta.url, "/entrar/?next=/restrita/")

    def test_perfil_fora_da_lista_e_recusado(self):
        with self.assertRaises(PermissionDenied):
            self.acessar(Usuario(tipo=Usuario.Tipo.SOLICITANTE))

    def test_perfis_da_lista_passam(self):
        for tipo in (Usuario.Tipo.GESTOR, Usuario.Tipo.ADMINISTRADOR):
            with self.subTest(tipo=tipo):
                self.assertEqual(self.acessar(Usuario(tipo=tipo)).content, b"ok")
