from rest_framework import serializers
class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=6000, trim_whitespace=True)
    conversation_id = serializers.UUIDField(required=False)
    response_language = serializers.ChoiceField(
        choices=[("auto", "Auto detect"), ("English", "English"), ("Hindi", "Hindi"), ("Marathi", "Marathi"), ("Spanish", "Spanish"), ("French", "French"), ("German", "German")],
        required=False, default="auto"
    )
    def validate_message(self, value):
        if not value.strip(): raise serializers.ValidationError("Message cannot be empty.")
        return value.strip()

class ComplaintAnalysisSerializer(serializers.Serializer):
    complaint = serializers.CharField(max_length=8000, trim_whitespace=True)
    def validate_complaint(self, value):
        if not value.strip(): raise serializers.ValidationError("Complaint cannot be empty.")
        return value.strip()
