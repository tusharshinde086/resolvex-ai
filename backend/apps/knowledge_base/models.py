import os
import uuid
from pathlib import Path
from django.conf import settings
from django.db import models

def knowledge_upload_path(instance, filename):
    safe_name = Path(filename).name.replace("\\", "_")
    return f"knowledge/{instance.business_id}/{uuid.uuid4().hex}_{safe_name}"

class KnowledgeDocument(models.Model):
    class Status(models.TextChoices):
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey("businesses.Business", on_delete=models.CASCADE, related_name="knowledge_documents")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="knowledge_documents")
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to=knowledge_upload_path)
    file_type = models.CharField(max_length=10)
    size_bytes = models.PositiveBigIntegerField(default=0)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PROCESSING)
    chunk_count = models.PositiveIntegerField(default=0)
    error_message = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["business", "status"])]

    def __str__(self):
        return f"{self.title} ({self.business_id})"
