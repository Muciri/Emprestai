from django import forms

from acervo.models import Categoria


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nome", "prazo_maximo_dias", "limite_itens"]
        labels = {
            "prazo_maximo_dias": "Prazo máximo de empréstimo (dias)",
            "limite_itens": "Limite de itens por solicitante",
        }
