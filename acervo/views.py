from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from acervo.forms import CategoriaForm
from acervo.models import Categoria, Usuario


def perfil(*tipos):
    def decorador(view):
        @login_required
        @wraps(view)
        def interna(request, *args, **kwargs):
            if request.user.tipo not in tipos:
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return interna

    return decorador


@login_required
def inicio(request):
    return render(request, "acervo/inicio.html")


@perfil(Usuario.Tipo.ADMINISTRADOR)
def categorias(request):
    return render(
        request,
        "acervo/categorias.html",
        {"categorias": Categoria.objects.order_by("nome")},
    )


@perfil(Usuario.Tipo.ADMINISTRADOR)
def categoria_form(request, pk=None):
    categoria = get_object_or_404(Categoria, pk=pk) if pk else None
    form = CategoriaForm(request.POST or None, instance=categoria)
    if form.is_valid():
        form.save()
        messages.success(
            request,
            f"Regras de {form.instance} salvas. Valem para os pedidos feitos a partir de agora.",
        )
        return redirect("categorias")
    return render(
        request, "acervo/categoria_form.html", {"form": form, "categoria": categoria}
    )
