from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from acervo.forms import (
    BuscaEquipamentoForm,
    CategoriaForm,
    DevolucaoForm,
    DisponiveisForm,
    EquipamentoForm,
    ManutencaoForm,
    PedidoForm,
    RelatorioForm,
)
from acervo.models import Categoria, Emprestimo, Equipamento, Manutencao, Usuario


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


def cartao(rotulo, numero, nome_da_url, atraso=False):
    # o destaque de atraso só aparece quando há algum atraso
    return {
        "rotulo": rotulo,
        "numero": numero,
        "url": reverse(nome_da_url),
        "atrasado": atraso and numero > 0,
    }


@login_required
def inicio(request):
    usuario = request.user
    Status = Emprestimo.Status
    resumo = []
    if usuario.tipo == Usuario.Tipo.SOLICITANTE:
        meus = usuario.emprestimos.all()
        resumo = [
            cartao(
                "Com você agora",
                meus.filter(status=Status.EM_ANDAMENTO).count(),
                "meus_emprestimos",
            ),
            cartao(
                "Em atraso", meus.atrasados().count(), "meus_emprestimos", atraso=True
            ),
            cartao(
                "Aguardando decisão",
                meus.filter(status=Status.PENDENTE).count(),
                "meus_emprestimos",
            ),
            cartao(
                "Aprovados, aguardando retirada",
                meus.filter(status=Status.APROVADO).count(),
                "meus_emprestimos",
            ),
        ]
    elif usuario.tipo == Usuario.Tipo.GESTOR:
        emprestimos = Emprestimo.objects.all()
        resumo = [
            cartao(
                "Pedidos pendentes",
                emprestimos.filter(status=Status.PENDENTE).count(),
                "pedidos_pendentes",
            ),
            cartao(
                "Entregas a fazer",
                emprestimos.filter(status=Status.APROVADO).count(),
                "emprestimos_aprovados",
            ),
            cartao(
                "Devoluções em andamento",
                emprestimos.filter(status=Status.EM_ANDAMENTO).count(),
                "emprestimos_em_andamento",
            ),
            cartao(
                "Em atraso",
                emprestimos.atrasados().count(),
                "emprestimos_em_andamento",
                atraso=True,
            ),
            cartao(
                "Equipamentos em manutenção",
                Manutencao.objects.filter(data_fim__isnull=True).count(),
                "manutencoes",
            ),
        ]
    elif usuario.tipo == Usuario.Tipo.ADMINISTRADOR:
        resumo = [
            cartao(
                "Empréstimos em atraso",
                Emprestimo.objects.atrasados().count(),
                "relatorio",
                atraso=True,
            ),
            cartao("Categorias cadastradas", Categoria.objects.count(), "categorias"),
        ]
    return render(request, "acervo/inicio.html", {"resumo": resumo})


@perfil(Usuario.Tipo.ADMINISTRADOR)
def categorias(request):
    return render(
        request,
        "acervo/categorias.html",
        {"categorias": Categoria.objects.order_by("nome")},
    )


@perfil(Usuario.Tipo.ADMINISTRADOR)
def relatorio(request):
    form = RelatorioForm(request.GET)
    atrasados = Emprestimo.objects.none()
    mais_usados = Equipamento.objects.none()
    if form.is_valid():
        filtros = form.cleaned_data
        atrasados = Emprestimo.objects.atrasados_no_periodo(
            filtros["inicio"], filtros["fim"], filtros["categoria"]
        )
        mais_usados = Equipamento.objects.mais_usados(
            filtros["inicio"], filtros["fim"], filtros["categoria"]
        )
    return render(
        request,
        "acervo/relatorio.html",
        {"form": form, "atrasados": atrasados, "mais_usados": mais_usados},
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


@perfil(Usuario.Tipo.GESTOR)
def equipamentos(request):
    lista = Equipamento.objects.select_related("categoria").order_by(
        "categoria__nome", "codigo_patrimonio"
    )
    return render(request, "acervo/equipamentos.html", {"equipamentos": lista})


@perfil(Usuario.Tipo.GESTOR)
def equipamento_form(request, pk=None):
    equipamento = get_object_or_404(Equipamento, pk=pk) if pk else None
    form = EquipamentoForm(request.POST or None, instance=equipamento)
    if form.is_valid():
        form.save()
        messages.success(request, f"Equipamento {form.instance} salvo.")
        return redirect("equipamentos")
    return render(
        request,
        "acervo/equipamento_form.html",
        {"form": form, "equipamento": equipamento},
    )


@perfil(Usuario.Tipo.SOLICITANTE)
def disponiveis(request):
    form = DisponiveisForm(request.GET)
    equipamentos = Equipamento.objects.none()
    if form.is_valid():
        dados = form.cleaned_data
        equipamentos = Equipamento.objects.disponiveis(
            dados["retirada"], dados["devolucao"]
        ).select_related("categoria")
        if dados["categoria"]:
            equipamentos = equipamentos.filter(categoria=dados["categoria"])
    return render(
        request,
        "acervo/disponiveis.html",
        {
            "form": form,
            "equipamentos": equipamentos.order_by("categoria__nome", "nome"),
        },
    )


@perfil(Usuario.Tipo.SOLICITANTE)
def pedir(request, pk):
    equipamento = get_object_or_404(
        Equipamento.objects.select_related("categoria"), pk=pk
    )
    pedido = Emprestimo(solicitante=request.user, equipamento=equipamento)
    form = PedidoForm(
        request.POST or None,
        instance=pedido,
        initial={
            "data_retirada_prevista": request.GET.get("retirada"),
            "data_devolucao_prevista": request.GET.get("devolucao"),
        },
    )
    if form.is_valid():
        form.save()
        messages.success(
            request,
            f"Pedido de {equipamento} enviado. Ele fica pendente até o gestor aprovar.",
        )
        return redirect("meus_emprestimos")
    return render(
        request, "acervo/pedir.html", {"form": form, "equipamento": equipamento}
    )


@perfil(Usuario.Tipo.SOLICITANTE)
def meus_emprestimos(request):
    emprestimos = request.user.emprestimos.select_related("equipamento").order_by(
        "-data_retirada_prevista", "-pk"
    )
    return render(request, "acervo/meus_emprestimos.html", {"emprestimos": emprestimos})


@perfil(Usuario.Tipo.SOLICITANTE)
@require_POST
def cancelar(request, pk):
    # pedido de outra pessoa dá 404, para não revelar que existe
    emprestimo = get_object_or_404(Emprestimo, pk=pk, solicitante=request.user)
    try:
        emprestimo.cancelar()
    except ValidationError as erro:
        messages.error(request, erro.messages[0])
    else:
        messages.success(request, f"Pedido de {emprestimo.equipamento} cancelado.")
    return redirect("meus_emprestimos")


@perfil(Usuario.Tipo.GESTOR)
def pedidos_pendentes(request):
    pedidos = (
        Emprestimo.objects.filter(status=Emprestimo.Status.PENDENTE)
        .select_related("solicitante", "equipamento")
        .order_by("data_solicitacao")
    )
    return render(request, "acervo/pedidos_pendentes.html", {"pedidos": pedidos})


@perfil(Usuario.Tipo.GESTOR)
@require_POST
def aprovar_pedido(request, pk):
    pedido = get_object_or_404(Emprestimo, pk=pk)
    try:
        pedido.aprovar(request.user)
        messages.success(request, f"Pedido de {pedido.equipamento} aprovado.")
    except ValidationError as erro:
        messages.error(request, erro.messages[0])
    return redirect("pedidos_pendentes")


@perfil(Usuario.Tipo.GESTOR)
@require_POST
def negar_pedido(request, pk):
    pedido = get_object_or_404(Emprestimo, pk=pk)
    try:
        pedido.negar(request.user)
        messages.success(request, f"Pedido de {pedido.equipamento} negado.")
    except ValidationError as erro:
        messages.error(request, erro.messages[0])
    return redirect("pedidos_pendentes")


@perfil(Usuario.Tipo.GESTOR)
def emprestimos_aprovados(request):
    emprestimos = (
        Emprestimo.objects.filter(status=Emprestimo.Status.APROVADO)
        .select_related("solicitante", "equipamento__categoria")
        .order_by("data_solicitacao")
    )
    return render(
        request, "acervo/emprestimos_aprovados.html", {"emprestimos": emprestimos}
    )


@perfil(Usuario.Tipo.GESTOR)
@require_POST
def registrar_entrega(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    try:
        emprestimo.registrar_entrega()
        messages.success(request, f"Entrega de {emprestimo.equipamento} registrada.")
    except ValidationError as erro:
        messages.error(request, erro.messages[0])
    return redirect("emprestimos_aprovados")


@perfil(Usuario.Tipo.GESTOR)
def manutencoes(request):
    registros = Manutencao.objects.select_related("equipamento").order_by(
        "-data_inicio"
    )
    busca = BuscaEquipamentoForm(request.GET)
    equipamentos = Equipamento.objects.sem_manutencao_aberta().order_by("nome")
    if busca.is_valid() and busca.cleaned_data["busca"]:
        equipamentos = equipamentos.busca(busca.cleaned_data["busca"])
    return render(
        request,
        "acervo/manutencoes.html",
        {"manutencoes": registros, "equipamentos": equipamentos, "busca": busca},
    )


@perfil(Usuario.Tipo.GESTOR)
def emprestimos_em_andamento(request):
    emprestimos = (
        Emprestimo.objects.filter(status=Emprestimo.Status.EM_ANDAMENTO)
        .select_related("solicitante", "equipamento")
        .order_by("data_devolucao_prevista")
    )
    return render(
        request,
        "acervo/emprestimos_em_andamento.html",
        {"emprestimos": emprestimos},
    )


@perfil(Usuario.Tipo.GESTOR)
def registrar_manutencao(request, pk):
    equipamento = get_object_or_404(Equipamento, pk=pk)
    form = ManutencaoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            Manutencao.abrir(equipamento, form.cleaned_data["motivo"], request.user)
        except ValidationError as erro:
            form.add_error(None, erro)
        else:
            messages.success(request, f"{equipamento} enviado para manutenção.")
            return redirect("manutencoes")
    return render(
        request,
        "acervo/registrar_manutencao.html",
        {"equipamento": equipamento, "form": form},
    )


@perfil(Usuario.Tipo.GESTOR)
@require_POST
def liberar_manutencao(request, pk):
    manutencao = get_object_or_404(Manutencao, pk=pk)
    try:
        manutencao.liberar(request.user)
    except ValidationError as erro:
        messages.error(request, erro.messages[0])
    else:
        messages.success(request, f"{manutencao.equipamento} liberado da manutenção.")
    return redirect("manutencoes")


@perfil(Usuario.Tipo.GESTOR)
def historico_manutencao(request, pk):
    equipamento = get_object_or_404(Equipamento, pk=pk)
    registros = equipamento.manutencoes.order_by("data_inicio")
    return render(
        request,
        "acervo/historico_manutencao.html",
        {"equipamento": equipamento, "manutencoes": registros},
    )


@perfil(Usuario.Tipo.GESTOR)
def registrar_devolucao(request, pk):
    emprestimo = get_object_or_404(
        Emprestimo.objects.select_related("equipamento__categoria"), pk=pk
    )
    form = DevolucaoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            emprestimo.registrar_devolucao(
                request.user,
                form.cleaned_data["condicao"],
                form.cleaned_data["observacoes"],
            )
        except ValidationError as erro:
            form.add_error(None, erro)
        else:
            messages.success(
                request, f"Devolução de {emprestimo.equipamento} registrada."
            )
            return redirect("emprestimos_em_andamento")
    return render(
        request,
        "acervo/registrar_devolucao.html",
        {"form": form, "emprestimo": emprestimo},
    )
