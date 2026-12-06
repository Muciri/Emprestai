from pathlib import Path

from django.conf import settings
from django.test import TestCase


class ComposeDadosIniciaisTests(TestCase):
    def test_compose_aguarda_banco_e_roda_carga_entre_migracao_e_servidor(self):
        compose = (Path(settings.BASE_DIR) / "docker-compose.yml").read_text()

        self.assertIn("condition: service_healthy", compose)
        self.assertIn("pg_isready", compose)
        migrar = compose.index("manage.py migrate")
        carregar = compose.index("manage.py carregar_dados_iniciais")
        servidor = compose.index("manage.py runserver")
        self.assertLess(migrar, carregar)
        self.assertLess(carregar, servidor)
