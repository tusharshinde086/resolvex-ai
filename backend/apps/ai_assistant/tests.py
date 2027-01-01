from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.businesses.models import Business, Membership


class AIEndpointTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(email="ai-user@example.com", password="StrongPass123!")
        self.business = Business.objects.create(name="AI Workspace")
        Membership.objects.create(user=self.user, business=self.business, role=Membership.Role.AGENT)
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.base = f"/api/businesses/{self.business.id}/ai/"

    def test_empty_complaint_is_rejected(self):
        response = self.client.post(f"{self.base}analyze-complaint/", {"complaint": "   "}, format="json")
        self.assertEqual(response.status_code, 400)

    @patch("apps.ai_assistant.views.analyze_complaint", side_effect=RuntimeError("AI key missing"))
    def test_provider_configuration_error_returns_service_unavailable(self, _mock_ai):
        response = self.client.post(
            f"{self.base}analyze-complaint/", {"complaint": "My order has not arrived"}, format="json"
        )
        self.assertEqual(response.status_code, 503)
        self.assertIn("detail", response.data)

    def test_non_member_cannot_access_ai_endpoint(self):
        outsider = get_user_model().objects.create_user(email="outsider@example.com", password="StrongPass123!")
        self.client.force_authenticate(outsider)
        response = self.client.post(
            f"{self.base}analyze-complaint/", {"complaint": "My order has not arrived"}, format="json"
        )
        self.assertIn(response.status_code, (403, 404))
