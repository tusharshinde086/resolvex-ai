from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.businesses.models import Business, Membership
from .models import KnowledgeDocument

User = get_user_model()


@override_settings(MEDIA_ROOT="/tmp/resolvex-test-media")
class KnowledgeBaseAccessTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(email="kb-owner@example.com", password="StrongPass123!")
        self.agent = User.objects.create_user(email="kb-agent@example.com", password="StrongPass123!")
        self.business = Business.objects.create(name="Knowledge Workspace")
        self.other_business = Business.objects.create(name="Other Workspace")
        Membership.objects.create(user=self.owner, business=self.business, role=Membership.Role.OWNER)
        Membership.objects.create(user=self.agent, business=self.business, role=Membership.Role.AGENT)
        self.client = APIClient()
        self.base = f"/api/businesses/{self.business.id}/knowledge/"

    def test_agent_can_list_but_cannot_upload(self):
        self.client.force_authenticate(self.agent)
        response = self.client.get(self.base)
        self.assertEqual(response.status_code, 200)
        upload = SimpleUploadedFile("guide.txt", b"Support policy", content_type="text/plain")
        response = self.client.post(self.base, {"file": upload}, format="multipart")
        self.assertEqual(response.status_code, 403)

    def test_upload_rejects_unsupported_extension(self):
        self.client.force_authenticate(self.owner)
        upload = SimpleUploadedFile("payload.exe", b"not allowed", content_type="application/octet-stream")
        response = self.client.post(self.base, {"file": upload}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(KnowledgeDocument.objects.filter(business=self.business).exists())

    @patch("apps.knowledge_base.views.index_document", return_value=3)
    def test_owner_can_upload_supported_text_document(self, _mock_index):
        self.client.force_authenticate(self.owner)
        upload = SimpleUploadedFile("returns-policy.txt", b"Returns are accepted within 30 days.", content_type="text/plain")
        response = self.client.post(self.base, {"file": upload}, format="multipart")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], KnowledgeDocument.Status.READY)
        self.assertEqual(response.data["chunk_count"], 3)

    def test_document_from_another_business_is_not_exposed(self):
        document = KnowledgeDocument.objects.create(
            business=self.other_business, uploaded_by=self.owner, title="Private policy",
            file=SimpleUploadedFile("private.txt", b"Private"), file_type="txt", size_bytes=7,
        )
        self.client.force_authenticate(self.owner)
        response = self.client.delete(f"{self.base}{document.id}/")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(KnowledgeDocument.objects.filter(id=document.id).exists())


class LocalEmbeddingServiceTests(TestCase):
    @patch("apps.knowledge_base.services._ollama_client")
    def test_local_embedding_uses_configured_ollama_model(self, mock_client_factory):
        from types import SimpleNamespace
        from apps.knowledge_base.services import _embed_texts
        mock_client = mock_client_factory.return_value
        mock_client.embed.return_value = SimpleNamespace(embeddings=[[0.1, 0.2, 0.3]])
        vectors = _embed_texts(["A support policy chunk"])
        self.assertEqual(vectors, [[0.1, 0.2, 0.3]])
        mock_client.embed.assert_called_once()
