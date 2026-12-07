from django.urls import path

from acervo import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("categorias/", views.categorias, name="categorias"),
    path("categorias/nova/", views.categoria_form, name="categoria_nova"),
    path("categorias/<int:pk>/", views.categoria_form, name="categoria_editar"),
    path("relatorio/", views.relatorio, name="relatorio"),
    path("equipamentos/", views.equipamentos, name="equipamentos"),
    path("equipamentos/novo/", views.equipamento_form, name="equipamento_novo"),
    path("equipamentos/<int:pk>/", views.equipamento_form, name="equipamento_editar"),
    path("disponiveis/", views.disponiveis, name="disponiveis"),
    path("equipamentos/<int:pk>/pedir/", views.pedir, name="pedir"),
    path("meus-emprestimos/", views.meus_emprestimos, name="meus_emprestimos"),
    path("meus-emprestimos/<int:pk>/cancelar/", views.cancelar, name="cancelar"),
    path("pedidos-pendentes/", views.pedidos_pendentes, name="pedidos_pendentes"),
    path("pedidos/<int:pk>/aprovar/", views.aprovar_pedido, name="aprovar_pedido"),
    path("pedidos/<int:pk>/negar/", views.negar_pedido, name="negar_pedido"),
    path(
        "emprestimos-aprovados/",
        views.emprestimos_aprovados,
        name="emprestimos_aprovados",
    ),
    path(
        "emprestimos/<int:pk>/entregar/",
        views.registrar_entrega,
        name="registrar_entrega",
    ),
    path("manutencoes/", views.manutencoes, name="manutencoes"),
    path(
        "equipamentos/<int:pk>/manutencao/",
        views.registrar_manutencao,
        name="registrar_manutencao",
    ),
    path(
        "manutencoes/<int:pk>/liberar/",
        views.liberar_manutencao,
        name="liberar_manutencao",
    ),
    path(
        "equipamentos/<int:pk>/historico-manutencao/",
        views.historico_manutencao,
        name="historico_manutencao",
    ),
    path(
        "emprestimos-em-andamento/",
        views.emprestimos_em_andamento,
        name="emprestimos_em_andamento",
    ),
    path(
        "emprestimos/<int:pk>/devolver/",
        views.registrar_devolucao,
        name="registrar_devolucao",
    ),
]
