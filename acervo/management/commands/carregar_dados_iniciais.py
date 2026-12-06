from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from acervo.models import (
    Categoria,
    Devolucao,
    Emprestimo,
    Equipamento,
    Manutencao,
    Usuario,
)


class Command(BaseCommand):
    help = "Carrega categorias, equipamentos e cenário de demonstração."

    @transaction.atomic
    def handle(self, *args, **options):
        categorias = {}
        for nome, prazo, limite in (
            ("Câmeras", 7, 2),
            ("Notebooks", 14, 1),
            ("Projetores", 3, 1),
            ("Drones", 2, 1),
        ):
            categorias[nome], _ = Categoria.objects.get_or_create(
                nome=nome,
                defaults={"prazo_maximo_dias": prazo, "limite_itens": limite},
            )

        solicitante = self._criar_usuario(
            "demo_solicitante",
            "Solicitante Demonstração",
            Usuario.Tipo.SOLICITANTE,
            "Demo-Solicitante-123!",
        )
        gestor = self._criar_usuario(
            "demo_gestor",
            "Gestor Demonstração",
            Usuario.Tipo.GESTOR,
            "Demo-Gestor-123!",
        )
        admin = self._criar_usuario(
            "demo_admin",
            "Administrador Demonstração",
            Usuario.Tipo.ADMINISTRADOR,
            "Demo-Admin-123!",
        )
        atrasado = self._criar_usuario(
            "demo_atrasado",
            "Solicitante com atraso",
            Usuario.Tipo.SOLICITANTE,
            "Demo-Atrasado-123!",
        )
        del admin

        especificacoes = (
            ("CAM-001", "Câmera principal", "Câmeras", False),
            ("CAM-002", "Câmera de vídeo", "Câmeras", False),
            ("CAM-003", "Câmera reserva", "Câmeras", False),
            ("NB-001", "Notebook de edição", "Notebooks", False),
            ("NB-002", "Notebook de campo", "Notebooks", False),
            ("NB-003", "Notebook reserva", "Notebooks", False),
            ("PROJ-001", "Projetor principal", "Projetores", False),
            ("PROJ-002", "Projetor portátil", "Projetores", False),
            ("DRO-001", "Drone de inspeção", "Drones", False),
            ("DRO-002", "Drone reserva", "Drones", False),
            ("CAM-004", "Câmera fora de uso", "Câmeras", True),
        )
        equipamentos = {}
        for codigo, nome, categoria, fora_de_uso in especificacoes:
            equipamentos[codigo], _ = Equipamento.objects.get_or_create(
                codigo_patrimonio=codigo,
                defaults={
                    "nome": nome,
                    "categoria": categorias[categoria],
                    "fora_de_uso": fora_de_uso,
                },
            )

        hoje = timezone.localdate()
        if Emprestimo.objects.filter(
            solicitante__username__startswith="demo_"
        ).exists():
            self.stdout.write(self.style.SUCCESS("Dados de demonstração prontos."))
            return

        Manutencao.objects.get_or_create(
            equipamento=equipamentos["DRO-002"],
            motivo="Manutenção preventiva de demonstração",
            defaults={"registrado_por": gestor},
        )
        Manutencao.objects.get_or_create(
            equipamento=equipamentos["CAM-003"],
            motivo="Troca de obturador de demonstração",
            defaults={
                "registrado_por": gestor,
                "liberado_por": gestor,
                "data_fim": timezone.now() - timedelta(days=2),
            },
        )
        manutencao_encerrada = Manutencao.objects.get(
            equipamento=equipamentos["CAM-003"],
            motivo="Troca de obturador de demonstração",
        )
        Manutencao.objects.filter(pk=manutencao_encerrada.pk).update(
            data_inicio=timezone.now() - timedelta(days=5)
        )

        def pedido(codigo, pessoa, retirada, devolucao, status, entrega=None):
            return Emprestimo.objects.get_or_create(
                equipamento=equipamentos[codigo],
                solicitante=pessoa,
                data_retirada_prevista=retirada,
                defaults={
                    "data_devolucao_prevista": devolucao,
                    "status": status,
                    "data_entrega": entrega,
                },
            )[0]

        pedido(
            "CAM-001",
            atrasado,
            hoje + timedelta(days=2),
            hoje + timedelta(days=4),
            Emprestimo.Status.APROVADO,
        )
        pedido(
            "NB-002",
            atrasado,
            hoje - timedelta(days=10),
            hoje - timedelta(days=3),
            Emprestimo.Status.EM_ANDAMENTO,
            timezone.now() - timedelta(days=10),
        )
        pedido(
            "DRO-001",
            atrasado,
            hoje + timedelta(days=1),
            hoje + timedelta(days=2),
            Emprestimo.Status.PENDENTE,
        )
        pedido(
            "NB-001",
            solicitante,
            hoje - timedelta(days=1),
            hoje + timedelta(days=5),
            Emprestimo.Status.EM_ANDAMENTO,
            timezone.now() - timedelta(days=1),
        )
        pedido(
            "NB-003",
            solicitante,
            hoje,
            hoje + timedelta(days=6),
            Emprestimo.Status.APROVADO,
        )
        pedido(
            "CAM-002",
            solicitante,
            hoje + timedelta(days=1),
            hoje + timedelta(days=5),
            Emprestimo.Status.PENDENTE,
        )
        pedido(
            "PROJ-001",
            solicitante,
            hoje,
            hoje + timedelta(days=2),
            Emprestimo.Status.APROVADO,
        )

        historico = (
            ("CAM-001", hoje - timedelta(days=60)),
            ("CAM-001", hoje - timedelta(days=50)),
            ("CAM-002", hoje - timedelta(days=45)),
            ("NB-001", hoje - timedelta(days=40)),
            ("PROJ-002", hoje - timedelta(days=35)),
            ("DRO-001", hoje - timedelta(days=30)),
        )
        for indice, (codigo, retirada) in enumerate(historico):
            emprestimo, _ = Emprestimo.objects.get_or_create(
                equipamento=equipamentos[codigo],
                solicitante=solicitante,
                data_retirada_prevista=retirada,
                defaults={
                    "data_devolucao_prevista": retirada + timedelta(days=2),
                    "status": Emprestimo.Status.DEVOLVIDO,
                    "data_entrega": timezone.make_aware(
                        datetime.combine(retirada, time.min)
                    ),
                },
            )
            Devolucao.objects.get_or_create(
                emprestimo=emprestimo,
                defaults={
                    "condicao": Devolucao.Condicao.BOM,
                    "observacoes": f"Demonstração de uso {indice + 1}",
                    "recebido_por": gestor,
                },
            )
            Devolucao.objects.filter(emprestimo=emprestimo).update(
                data_devolucao=timezone.make_aware(
                    datetime.combine(emprestimo.data_devolucao_prevista, time.min)
                )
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
        return usuario
