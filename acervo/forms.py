from django import forms
from django.utils import timezone

from acervo.models import Categoria, Devolucao, Emprestimo, Equipamento, Manutencao


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nome", "prazo_maximo_dias", "limite_itens"]
        labels = {
            "prazo_maximo_dias": "Prazo máximo de empréstimo (dias)",
            "limite_itens": "Limite de itens por solicitante",
        }


class EquipamentoForm(forms.ModelForm):
    class Meta:
        model = Equipamento
        fields = ["nome", "codigo_patrimonio", "categoria", "fora_de_uso"]
        labels = {
            "nome": "Nome",
            "codigo_patrimonio": "Código de patrimônio",
            "categoria": "Categoria",
            "fora_de_uso": "Fora de uso",
        }
        help_texts = {
            "fora_de_uso": "Equipamento fora de uso não aparece como disponível "
            "e não pode ser pedido nem entregue.",
        }
        # a mensagem padrão do Django usaria o nome do campo do model
        error_messages = {
            "codigo_patrimonio": {
                "unique": "Já existe um equipamento com este código de patrimônio.",
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["categoria"].queryset = Categoria.objects.order_by("nome")
        # a caixa fica antes do rótulo, então o rótulo não leva dois pontos
        self.fields["fora_de_uso"].label_suffix = ""


class DataInput(forms.DateInput):
    input_type = "date"

    def __init__(self):
        super().__init__(format="%Y-%m-%d")


class DisponiveisForm(forms.Form):
    categoria = forms.ModelChoiceField(
        Categoria.objects.order_by("nome"), required=False, empty_label="Todas"
    )
    retirada = forms.DateField(required=False, widget=DataInput())
    devolucao = forms.DateField(label="Devolução", required=False, widget=DataInput())

    def clean(self):
        dados = super().clean()
        # sem período, vale hoje; sem devolução, só o dia da retirada
        dados["retirada"] = dados.get("retirada") or timezone.localdate()
        dados["devolucao"] = dados.get("devolucao") or dados["retirada"]
        if dados["devolucao"] < dados["retirada"]:
            raise forms.ValidationError("A devolução não pode ser antes da retirada.")
        return dados


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ["data_retirada_prevista", "data_devolucao_prevista"]
        labels = {
            "data_retirada_prevista": "Retirada",
            "data_devolucao_prevista": "Devolução",
        }
        widgets = {
            "data_retirada_prevista": DataInput(),
            "data_devolucao_prevista": DataInput(),
        }


class RelatorioForm(forms.Form):
    categoria = forms.ModelChoiceField(
        Categoria.objects.order_by("nome"), required=False, empty_label="Todas"
    )
    inicio = forms.DateField(label="De", required=False, widget=DataInput())
    fim = forms.DateField(label="Até", required=False, widget=DataInput())

    def clean(self):
        dados = super().clean()
        inicio = dados.get("inicio")
        fim = dados.get("fim")
        if inicio and fim and fim < inicio:
            raise forms.ValidationError(
                "A data final não pode ser antes da data inicial."
            )
        return dados


class ManutencaoForm(forms.ModelForm):
    class Meta:
        model = Manutencao
        fields = ["motivo"]
        labels = {"motivo": "Motivo da manutenção"}


class BuscaEquipamentoForm(forms.Form):
    busca = forms.CharField(
        label="Buscar equipamento",
        required=False,
        max_length=150,
        help_text="Nome ou código de patrimônio.",
    )


class DevolucaoForm(forms.ModelForm):
    class Meta:
        model = Devolucao
        fields = ["condicao", "observacoes"]
        labels = {"condicao": "Condição", "observacoes": "Observações"}
