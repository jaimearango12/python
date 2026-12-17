from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Grupo, Tarea, Trimestre

User = get_user_model()


class TaskFlowIntegracionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="Clave1234!")
        self.api = APIClient()
        self.grupo_a = Grupo.objects.create(nombre="Grupo A", jornada="General")
        self.trimestre_1 = Trimestre.objects.create(
            nombre="Trimestre 1",
            fecha_inicio=date(2026, 9, 1),
            fecha_fin=date(2026, 11, 30),
            estado=Trimestre.ESTADO_EN_CURSO,
        )

    def test_relaciones_grupo_y_trimestre(self):
        tarea = Tarea.objects.create(
            titulo="Configurar API REST",
            sprint="Sprint 1",
            departamento="Backend",
            fecha_limite=date(2026, 12, 15),
            estado=Tarea.ESTADO_PENDIENTE,
            grupo=self.grupo_a,
        )
        self.trimestre_1.tareas.add(tarea)

        self.assertEqual(self.grupo_a.tareas.count(), 1)
        self.assertEqual(tarea.trimestres.count(), 1)

    def test_vistas_html_responden_200(self):
        self.assertEqual(self.client.get(reverse("listar")).status_code, 200)
        self.assertEqual(self.client.get(reverse("relaciones")).status_code, 302)

        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("relaciones")).status_code, 200)
        self.assertEqual(self.client.get(reverse("panel_frontend")).status_code, 200)

    def test_api_escritura_requiere_autenticacion(self):
        resp = self.api.post(
            "/api/tareas/",
            {
                "titulo": "Tarea sin auth",
                "departamento": "QA",
                "fecha_limite": "2026-12-20",
            },
            format="json",
        )
        self.assertIn(resp.status_code, [401, 403])

    def test_api_crud_relacional_autenticado(self):
        self.api.force_authenticate(user=self.user)
        creada = self.api.post(
            "/api/tareas/",
            {
                "titulo": "Implementar panel",
                "sprint": "Sprint 2",
                "departamento": "Frontend",
                "fecha_limite": "2026-12-22",
                "estado": Tarea.ESTADO_EN_PROCESO,
                "grupo": self.grupo_a.id,
                "trimestres": [self.trimestre_1.id],
            },
            format="json",
        )
        self.assertEqual(creada.status_code, 201)
        self.assertEqual(creada.data["grupo_nombre"], "Grupo A")

        tarea_id = creada.data["id"]
        actualizada = self.api.patch(
            f"/api/tareas/{tarea_id}/",
            {"estado": Tarea.ESTADO_COMPLETADA},
            format="json",
        )
        self.assertEqual(actualizada.status_code, 200)
        self.assertEqual(actualizada.data["estado"], Tarea.ESTADO_COMPLETADA)