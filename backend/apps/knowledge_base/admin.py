from django.contrib import admin
from .models import KnowledgeDocument

@admin.register(KnowledgeDocument)
class KnowledgeDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "business", "file_type", "status", "chunk_count", "created_at")
    list_filter = ("status", "file_type")
    search_fields = ("title", "business__name")
