from django.core.management.base import BaseCommand
from django.db import transaction

from acervo.models import Categoria, Equipamento, Usuario


class Command(BaseCommand):
    help = "Carrega categorias, equipamentos e contas de demonstração."

    @transaction.atomic
    def handle(self, *args, **options):
        cameras, _ = Categoria.objects.get_or_create(
            nome="Demo Câmeras",
            defaults={"prazo_maximo_dias": 7, "limite_itens": 2},
        )
        notebooks, _ = Categoria.objects.get_or_create(
            nome="Demo Notebooks",
            defaults={"prazo_maximo_dias": 14, "limite_itens": 1},
        )
        Equipamento.objects.get_or_create(
            codigo_patrimonio="DEMO-CAM-001",
            defaults={
                "nome": "Câmera de demonstração",
                "categoria": cameras,
            },
        )
        Equipamento.objects.get_or_create(
            codigo_patrimonio="DEMO-NB-001",
            defaults={
                "nome": "Notebook de demonstração",
                "categoria": notebooks,
            },
        )
        self._criar_usuario(
            "demo_solicitante",
            "Solicitante Demonstração",
            Usuario.Tipo.SOLICITANTE,
            "Demo-Solicitante-123!",
        )
        self._criar_usuario(
            "demo_gestor",
            "Gestor Demonstração",
            Usuario.Tipo.GESTOR,
            "Demo-Gestor-123!",
        )
        self._criar_usuario(
            "demo_admin",
            "Administrador Demonstração",
            Usuario.Tipo.ADMINISTRADOR,
            "Demo-Admin-123!",
        )
        self.stdout.write(self.style.SUCCESS("Dados de demonstração prontos."))

    @staticmethod
    def _criar_usuario(username, first_name, tipo, password):
        usuario, criado = Usuario.objects.get_or_create(
            username=username,
            defaults={"first_name": first_name, "tipo": tipo},
        )
        if criado:
            usuario.set_password(password)
            usuario.save(update_fields=["password"])
