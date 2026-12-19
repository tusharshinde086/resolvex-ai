import logging
from pathlib import Path
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.businesses.models import Business, Membership
from apps.businesses.permissions import IsBusinessMember
from .models import KnowledgeDocument
from .serializers import KnowledgeDocumentSerializer, KnowledgeUploadSerializer
from .services import delete_document_vectors, index_document

logger = logging.getLogger(__name__)

def _business_for_user(business_id, user):
    return get_object_or_404(Business.objects.filter(
        id=business_id, is_active=True, memberships__user=user, memberships__is_active=True
    ))

def _is_admin(user, business):
    return Membership.objects.filter(
        user=user, business=business, is_active=True,
        role__in=[Membership.Role.OWNER, Membership.Role.ADMIN],
    ).exists()

class KnowledgeDocumentListUploadView(APIView):
    permission_classes = [IsAuthenticated, IsBusinessMember]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request, business_id):
        business = _business_for_user(business_id, request.user)
        docs = KnowledgeDocument.objects.filter(business=business)
        return Response(KnowledgeDocumentSerializer(docs, many=True).data)

    def post(self, request, business_id):
        business = _business_for_user(business_id, request.user)
        if not _is_admin(request.user, business):
            return Response({"detail": "Only business owners and admins can upload knowledge documents."}, status=status.HTTP_403_FORBIDDEN)
        serializer = KnowledgeUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        uploaded = serializer.validated_data["file"]
        file_type = Path(uploaded.name).suffix.lower().lstrip(".")
        document = KnowledgeDocument.objects.create(
            business=business, uploaded_by=request.user, title=Path(uploaded.name).stem[:255],
            file=uploaded, file_type=file_type, size_bytes=uploaded.size,
            status=KnowledgeDocument.Status.PROCESSING,
        )
        try:
            count = index_document(document)
            document.chunk_count = count
            document.status = KnowledgeDocument.Status.READY
            document.error_message = ""
            document.save(update_fields=["chunk_count", "status", "error_message", "updated_at"])
            return Response(KnowledgeDocumentSerializer(document).data, status=status.HTTP_201_CREATED)
        except Exception as exc:
            logger.exception("Knowledge indexing failed for document %s", document.id)
            document.status = KnowledgeDocument.Status.FAILED
            document.error_message = str(exc)[:500]
            document.save(update_fields=["status", "error_message", "updated_at"])
            return Response({"detail": f"Document was uploaded but indexing failed: {document.error_message}", "document": KnowledgeDocumentSerializer(document).data}, status=status.HTTP_502_BAD_GATEWAY)

class KnowledgeDocumentDetailView(APIView):
    permission_classes = [IsAuthenticated, IsBusinessMember]

    def delete(self, request, business_id, document_id):
        business = _business_for_user(business_id, request.user)
        if not _is_admin(request.user, business):
            return Response({"detail": "Only business owners and admins can delete knowledge documents."}, status=status.HTTP_403_FORBIDDEN)
        document = get_object_or_404(KnowledgeDocument, id=document_id, business=business)
        delete_document_vectors(document)
        document.file.delete(save=False)
        document.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
