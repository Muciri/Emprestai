from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render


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
