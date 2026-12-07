from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.db.models import Count, Q
from django.utils import timezone


class Usuario(AbstractUser):
    class Tipo(models.TextChoices):
        SOLICITANTE = "SOLICITANTE", "Solicitante"
        GESTOR = "GESTOR", "Gestor do acervo"
        ADMINISTRADOR = "ADMINISTRADOR", "Administrador"

    tipo = models.CharField(max_length=20, choices=Tipo, default=Tipo.SOLICITANTE)


class Categoria(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    prazo_maximo_dias = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    limite_itens = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def __str__(self):
        return self.nome


class EquipamentoQuerySet(models.QuerySet):
    def disponiveis(self, inicio, fim):
        reservas = Emprestimo.objects.filter(
            status__in=[
                Emprestimo.Status.PENDENTE,
                Emprestimo.Status.APROVADO,
                Emprestimo.Status.EM_ANDAMENTO,
            ],
            data_retirada_prevista__lte=fim,
            data_devolucao_prevista__gte=inicio,
        )
        # atrasado: o item não voltou, então bloqueia qualquer período
        reservas = reservas | Emprestimo.objects.atrasados()
        manutencoes_abertas = Manutencao.objects.filter(data_fim__isnull=True)
        return (
            self.filter(fora_de_uso=False)
            .exclude(pk__in=reservas.values("equipamento"))
            .exclude(pk__in=manutencoes_abertas.values("equipamento"))
        )

    def mais_usados(self, inicio=None, fim=None, categoria=None):
        emprestimos_entregues = (
            Emprestimo.Status.EM_ANDAMENTO,
            Emprestimo.Status.DEVOLVIDO,
        )
        filtros = Q(
            emprestimos__status__in=emprestimos_entregues,
            emprestimos__data_entrega__isnull=False,
        )
        if inicio:
            filtros &= Q(emprestimos__data_entrega__date__gte=inicio)
        if fim:
            filtros &= Q(emprestimos__data_entrega__date__lte=fim)
        if categoria:
            queryset = self.filter(categoria=categoria)
        else:
            queryset = self
        return (
            queryset.values("pk", "nome", "codigo_patrimonio", "categoria__nome")
            .annotate(quantidade_emprestimos=Count("emprestimos__pk", filter=filtros))
            .filter(quantidade_emprestimos__gt=0)
            .order_by("-quantidade_emprestimos", "nome", "codigo_patrimonio")
        )

    def sem_manutencao_aberta(self):
        manutencoes_abertas = Manutencao.objects.filter(data_fim__isnull=True)
        return self.exclude(pk__in=manutencoes_abertas.values("equipamento"))

    def busca(self, texto):
        return self.filter(
            Q(nome__icontains=texto) | Q(codigo_patrimonio__icontains=texto)
        )


class Equipamento(models.Model):
    nome = models.CharField(max_length=150)
    codigo_patrimonio = models.CharField(max_length=50, unique=True)
    categoria = models.ForeignKey(
        Categoria, on_delete=models.PROTECT, related_name="equipamentos"
    )
    fora_de_uso = models.BooleanField(default=False)

    objects = EquipamentoQuerySet.as_manager()

    def __str__(self):
        return f"{self.nome} ({self.codigo_patrimonio})"


class EmprestimoQuerySet(models.QuerySet):
    def atrasados(self):
        return self.filter(
            status=Emprestimo.Status.EM_ANDAMENTO,
            data_devolucao_prevista__lt=timezone.localdate(),
        )

    def atrasados_no_periodo(self, inicio=None, fim=None, categoria=None):
        queryset = self.atrasados()
        if inicio:
            queryset = queryset.filter(data_devolucao_prevista__gte=inicio)
        if fim:
            queryset = queryset.filter(data_devolucao_prevista__lte=fim)
        if categoria:
            queryset = queryset.filter(equipamento__categoria=categoria)
        return queryset.select_related("solicitante", "equipamento__categoria")


class Emprestimo(models.Model):
    class Status(models.TextChoices):
        PENDENTE = "PENDENTE", "Pendente"
        APROVADO = "APROVADO", "Aprovado"
        NEGADO = "NEGADO", "Negado"
        CANCELADO = "CANCELADO", "Cancelado"
        EM_ANDAMENTO = "EM_ANDAMENTO", "Em andamento"
        DEVOLVIDO = "DEVOLVIDO", "Devolvido"

    solicitante = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, related_name="emprestimos"
    )
    equipamento = models.ForeignKey(
        Equipamento, on_delete=models.PROTECT, related_name="emprestimos"
    )
    data_solicitacao = models.DateTimeField(auto_now_add=True)
    data_retirada_prevista = models.DateField()
    data_devolucao_prevista = models.DateField()
    data_entrega = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status, default=Status.PENDENTE)
    aprovado_por = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="emprestimos_aprovados",
    )
    motivo_recusa = models.TextField(blank=True)
    prazo_maximo_aplicado = models.PositiveIntegerField(editable=False)
    limite_itens_aplicado = models.PositiveIntegerField(editable=False)

    objects = EmprestimoQuerySet.as_manager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    data_devolucao_prevista__gte=models.F("data_retirada_prevista")
                ),
                name="devolucao_depois_da_retirada",
                violation_error_message="A devolução não pode ser antes da retirada.",
            )
        ]

    def __str__(self):
        return f"{self.equipamento} para {self.solicitante}"

    def clean(self):
        retirada = self.data_retirada_prevista
        devolucao = self.data_devolucao_prevista
        # só o pedido novo é conferido; datas invertidas ficam para a constraint
        if not (self._state.adding and self.equipamento_id and retirada and devolucao):
            return
        if devolucao < retirada:
            return

        if retirada < timezone.localdate():
            raise ValidationError(
                {"data_retirada_prevista": "A retirada não pode ser antes de hoje."}
            )

        categoria = Categoria.objects.get(pk=self.equipamento.categoria_id)
        if (devolucao - retirada).days > categoria.prazo_maximo_dias:
            raise ValidationError(
                {
                    "data_devolucao_prevista": (
                        f"O prazo máximo para {categoria} é de "
                        f"{categoria.prazo_maximo_dias} dias."
                    )
                }
            )

        disponivel = Equipamento.objects.disponiveis(retirada, devolucao)
        if not disponivel.filter(pk=self.equipamento_id).exists():
            raise ValidationError(
                f"{self.equipamento} não pode ser pedido nesse período: "
                f"{self.motivo_indisponivel()}."
            )

    def motivo_indisponivel(self):
        if self.equipamento.fora_de_uso:
            return "está fora de uso"
        if self.equipamento.manutencoes.filter(data_fim__isnull=True).exists():
            return "está em manutenção"
        return "já está emprestado ou reservado em algum dia do período"

    @property
    def atrasado(self):
        return (
            self.status == self.Status.EM_ANDAMENTO
            and self.data_devolucao_prevista < timezone.localdate()
        )

    @property
    def dias_atraso(self):
        return (timezone.localdate() - self.data_devolucao_prevista).days

    @property
    def pode_ser_cancelado(self):
        return self.status in (self.Status.PENDENTE, self.Status.APROVADO)

    def cancelar(self):
        if self.status == self.Status.EM_ANDAMENTO:
            raise ValidationError(
                "O equipamento já foi entregue: este empréstimo só termina com a devolução."
            )
        if not self.pode_ser_cancelado:
            raise ValidationError(
                f"Este pedido já terminou ({self.get_status_display().lower()}) "
                "e não pode ser cancelado."
            )
        self.status = self.Status.CANCELADO
        self.save(update_fields=["status"])

    def aprovar(self, gestor):
        if self.status != self.Status.PENDENTE:
            raise ValidationError("Só pedidos pendentes podem ser decididos.")
        atraso = (
            Emprestimo.objects.atrasados()
            .filter(solicitante=self.solicitante)
            .select_related("equipamento")
            .first()
        )
        if atraso:
            raise ValidationError(
                f"A aprovação foi recusada: {atraso.equipamento} está pendente de devolução em atraso."
            )
        self.status = self.Status.APROVADO
        self.aprovado_por = gestor
        self.save(update_fields=["status", "aprovado_por"])

    def negar(self, gestor):
        if self.status != self.Status.PENDENTE:
            raise ValidationError("Só pedidos pendentes podem ser decididos.")
        self.status = self.Status.NEGADO
        self.aprovado_por = gestor
        self.save(update_fields=["status", "aprovado_por"])

    def registrar_entrega(self):
        if self.status != self.Status.APROVADO:
            raise ValidationError(
                "Só empréstimos aprovados podem ter a entrega registrada."
            )
        if self.equipamento.fora_de_uso:
            raise ValidationError(
                f"A entrega foi recusada: {self.equipamento} está fora de uso."
            )
        if self.equipamento.manutencoes.filter(data_fim__isnull=True).exists():
            raise ValidationError(
                f"A entrega foi recusada: {self.equipamento} está em manutenção."
            )
        em_posse = (
            Emprestimo.objects.filter(
                solicitante=self.solicitante,
                status=self.Status.EM_ANDAMENTO,
                equipamento__categoria_id=self.equipamento.categoria_id,
            )
            .exclude(pk=self.pk)
            .count()
        )
        if em_posse >= self.limite_itens_aplicado:
            unidade = "item" if self.limite_itens_aplicado == 1 else "itens"
            raise ValidationError(
                f"O solicitante atingiu o limite de {self.limite_itens_aplicado} "
                f"{unidade} da categoria {self.equipamento.categoria}."
            )
        self.status = self.Status.EM_ANDAMENTO
        self.data_entrega = timezone.now()
        self.save(update_fields=["status", "data_entrega"])

    @transaction.atomic
    def registrar_devolucao(self, gestor, condicao, observacoes=""):
        if self.status != self.Status.EM_ANDAMENTO:
            raise ValidationError(
                "Só empréstimos em andamento podem ter a devolução registrada."
            )
        devolucao = Devolucao.objects.create(
            emprestimo=self,
            condicao=condicao,
            observacoes=observacoes,
            recebido_por=gestor,
        )
        self.status = self.Status.DEVOLVIDO
        self.save(update_fields=["status"])
        if devolucao.precisa_manutencao:
            motivo = f"Equipamento devolvido: {devolucao.get_condicao_display()}."
            if observacoes:
                motivo = f"{motivo} {observacoes}"
            Manutencao.objects.create(
                equipamento=self.equipamento,
                devolucao=devolucao,
                motivo=motivo,
                registrado_por=gestor,
            )
        return devolucao

    def save(self, *args, **kwargs):
        # as regras ficam congeladas no pedido: mudar a categoria não o afeta
        if self._state.adding:
            # lida do banco: a categoria em memória pode estar desatualizada
            categoria = Categoria.objects.get(pk=self.equipamento.categoria_id)
            self.prazo_maximo_aplicado = categoria.prazo_maximo_dias
            self.limite_itens_aplicado = categoria.limite_itens
        super().save(*args, **kwargs)


class Devolucao(models.Model):
    class Condicao(models.TextChoices):
        BOM = "BOM", "Bom estado"
        DANIFICADO = "DANIFICADO", "Danificado"
        COM_DEFEITO = "COM_DEFEITO", "Com defeito"

    emprestimo = models.OneToOneField(
        Emprestimo, on_delete=models.PROTECT, related_name="devolucao"
    )
    data_devolucao = models.DateTimeField(auto_now_add=True)
    condicao = models.CharField(max_length=20, choices=Condicao)
    observacoes = models.TextField(blank=True)
    recebido_por = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, related_name="devolucoes_recebidas"
    )

    def __str__(self):
        return f"Devolução de {self.emprestimo}"

    @property
    def precisa_manutencao(self):
        # danificado: estrago de quem pegou; com defeito: desgaste do aparelho
        return self.condicao != self.Condicao.BOM


class Manutencao(models.Model):
    equipamento = models.ForeignKey(
        Equipamento, on_delete=models.PROTECT, related_name="manutencoes"
    )
    devolucao = models.OneToOneField(
        Devolucao,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="manutencao",
    )
    motivo = models.TextField()
    data_inicio = models.DateTimeField(auto_now_add=True)
    data_fim = models.DateTimeField(null=True, blank=True)
    registrado_por = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, related_name="manutencoes_registradas"
    )
    liberado_por = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="manutencoes_liberadas",
    )

    def __str__(self):
        return f"Manutenção de {self.equipamento}"

    @classmethod
    @transaction.atomic
    def abrir(cls, equipamento, motivo, gestor):
        if cls.objects.filter(equipamento=equipamento, data_fim__isnull=True).exists():
            raise ValidationError(f"{equipamento} já possui uma manutenção em aberto.")
        return cls.objects.create(
            equipamento=equipamento,
            motivo=motivo,
            registrado_por=gestor,
        )

    @transaction.atomic
    def liberar(self, gestor):
        if self.data_fim is not None:
            raise ValidationError("Esta manutenção já foi encerrada.")
        self.data_fim = timezone.now()
        self.liberado_por = gestor
        self.save(update_fields=["data_fim", "liberado_por"])
