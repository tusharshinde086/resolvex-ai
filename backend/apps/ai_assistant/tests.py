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

    def test_chat_language_choice_is_validated(self):
        from apps.ai_assistant.serializers import ChatRequestSerializer
        serializer = ChatRequestSerializer(data={"message": "नमस्कार", "response_language": "Marathi"})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["response_language"], "Marathi")

    def test_unsupported_chat_language_is_rejected(self):
        from apps.ai_assistant.serializers import ChatRequestSerializer
        serializer = ChatRequestSerializer(data={"message": "Hello", "response_language": "Klingon"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("response_language", serializer.errors)

    @patch("apps.ai_assistant.views.get_mongo_database")
    def test_interaction_analytics_are_business_scoped(self, mock_database):
        from unittest.mock import MagicMock
        collection = MagicMock()
        collection.find.return_value = [{
            "response_language": "Marathi",
            "messages": [
                {"role": "user", "interaction": {"intent": "delivery", "sentiment": "Negative", "needs_human_review": True}},
                {"role": "assistant", "content": "I can help."},
            ],
        }]
        mock_database.return_value.__getitem__.return_value = collection
        response = self.client.get(f"{self.base}analytics/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["conversation_count"], 1)
        self.assertEqual(response.data["intent_distribution"], {"delivery": 1})
        collection.find.assert_called_once_with({"business_id": str(self.business.id)}, {"messages": 1, "response_language": 1, "updated_at": 1})


class LocalOllamaServiceTests(TestCase):
    @patch("apps.ai_assistant.services._generate_text", return_value='{"category":"Delivery","sentiment":"Negative","priority":"High","summary":"Order delayed","suggested_department":"Logistics","suggested_reply":"We will check the delivery status.","needs_human_review":true}')
    def test_complaint_analysis_validates_local_model_json(self, mock_generate):
        from apps.ai_assistant.services import analyze_complaint
        result = analyze_complaint("My order is late")
        self.assertEqual(result["category"], "Delivery")
        self.assertTrue(result["needs_human_review"])
        self.assertTrue(mock_generate.called)

    @patch("apps.ai_assistant.services._generate_text", return_value='{"intent":"delivery","sentiment":"Negative","summary":"Customer reports a late delivery.","urgency":"Medium","needs_human_review":false}')
    def test_interaction_analysis_returns_validated_metadata(self, _mock_generate):
        from apps.ai_assistant.services import analyze_customer_interaction
        result = analyze_customer_interaction("Where is my package?")
        self.assertEqual(result["intent"], "delivery")
        self.assertEqual(result["urgency"], "Medium")
