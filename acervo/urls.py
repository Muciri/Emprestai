from django.urls import path

from acervo import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("categorias/", views.categorias, name="categorias"),
    path("categorias/nova/", views.categoria_form, name="categoria_nova"),
    path("categorias/<int:pk>/", views.categoria_form, name="categoria_editar"),
    path("disponiveis/", views.disponiveis, name="disponiveis"),
    path("equipamentos/<int:pk>/pedir/", views.pedir, name="pedir"),
    path("meus-emprestimos/", views.meus_emprestimos, name="meus_emprestimos"),
    path("meus-emprestimos/<int:pk>/cancelar/", views.cancelar, name="cancelar"),
]
