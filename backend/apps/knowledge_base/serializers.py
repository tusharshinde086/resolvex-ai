from rest_framework import serializers
from .models import KnowledgeDocument

class KnowledgeDocumentSerializer(serializers.ModelSerializer):
    uploaded_by_email = serializers.EmailField(source="uploaded_by.email", read_only=True)
    class Meta:
        model = KnowledgeDocument
        fields = ["id", "title", "file_type", "size_bytes", "status", "chunk_count", "error_message", "uploaded_by_email", "created_at"]
        read_only_fields = fields

class KnowledgeUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    def validate_file(self, value):
        name = value.name.lower()
        if not (name.endswith(".pdf") or name.endswith(".txt")):
            raise serializers.ValidationError("Only PDF and TXT files are supported.")
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("Maximum document size is 10 MB.")
        if name.endswith(".pdf"):
            head = value.read(5)
            value.seek(0)
            if head != b"%PDF-":
                raise serializers.ValidationError("The uploaded file does not appear to be a valid PDF.")
        return value
