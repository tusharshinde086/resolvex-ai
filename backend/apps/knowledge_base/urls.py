from django.urls import path
from .views import KnowledgeDocumentListUploadView, KnowledgeDocumentDetailView

urlpatterns = [
    path("", KnowledgeDocumentListUploadView.as_view(), name="knowledge-documents"),
    path("<uuid:document_id>/", KnowledgeDocumentDetailView.as_view(), name="knowledge-document-detail"),
]
