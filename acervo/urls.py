from django.urls import path

from acervo import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
]
