from django.conf import settings
from rest_framework.test import APITestCase

from users.models import User
from .models import ModelCatalog, UserModelAllocation


class ModelCatalogTests(APITestCase):
    def setUp(self):
        self.super_admin_username = getattr(settings, "SUPER_ADMIN_USERNAME", "caihd")
        self.super_admin = User.objects.create_user(username=self.super_admin_username, password="pass")
        self.super_admin.is_superuser = True
        self.super_admin.is_staff = True
        self.super_admin.save(update_fields=["is_superuser", "is_staff"])
        self.normal_user = User.objects.create_user(username="normal", password="pass")

        ModelCatalog.objects.update_or_create(
            model_id="zhipu",
            defaults={"name": "智谱", "provider": "zhipu", "is_visible": True, "sort_order": 1},
        )
        ModelCatalog.objects.update_or_create(
            model_id="deepseek",
            defaults={"name": "DeepSeek", "provider": "deepseek", "is_visible": False, "sort_order": 2},
        )
        UserModelAllocation.objects.update_or_create(
            user=self.normal_user,
            model_id="zhipu",
            defaults={"assigned_by": self.super_admin},
        )

    def test_models_endpoint_hides_invisible(self):
        self.client.force_authenticate(user=self.normal_user)
        resp = self.client.get("/api/models/")
        self.assertEqual(resp.status_code, 200)
        ids = {item["id"] for item in resp.json()}
        self.assertIn("zhipu", ids)
        self.assertNotIn("deepseek", ids)

    def test_admin_models_requires_super_admin(self):
        self.client.force_authenticate(user=self.normal_user)
        resp = self.client.get("/api/admin/models/")
        self.assertEqual(resp.status_code, 403)

        self.client.force_authenticate(user=self.super_admin)
        resp = self.client.get("/api/admin/models/")
        self.assertEqual(resp.status_code, 200)
        ids = {item["id"] for item in resp.json()}
        self.assertIn("deepseek", ids)

    def test_chat_blocks_invisible_model(self):
        self.client.force_authenticate(user=self.normal_user)
        resp = self.client.post("/api/chat/", {"message": "hi", "hasFile": False, "model": "deepseek"}, format="json")
        self.assertEqual(resp.status_code, 403)
