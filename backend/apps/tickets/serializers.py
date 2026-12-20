from rest_framework import serializers
from apps.businesses.models import Membership
from .models import Ticket

class TicketSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.SerializerMethodField()
    is_overdue = serializers.ReadOnlyField()

    class Meta:
        model = Ticket
        fields = ["id", "customer_name", "customer_email", "subject", "description", "category", "priority", "sentiment", "status", "channel", "ai_summary", "suggested_reply", "needs_human_review", "ai_analysis_status", "assigned_to", "assigned_to_name", "sla_due_at", "resolved_at", "is_overdue", "created_at", "updated_at"]
        read_only_fields = ["id", "sentiment", "ai_summary", "suggested_reply", "needs_human_review", "ai_analysis_status", "assigned_to_name", "sla_due_at", "resolved_at", "is_overdue", "created_at", "updated_at"]

    def get_assigned_to_name(self, obj):
        if not obj.assigned_to:
            return None
        return obj.assigned_to.get_full_name() or obj.assigned_to.email

    def validate_assigned_to(self, user):
        if user is None:
            return user
        business_id = self.context["view"].kwargs["business_id"]
        if not Membership.objects.filter(user=user, business_id=business_id, is_active=True, business__is_active=True).exists():
            raise serializers.ValidationError("The selected agent is not an active member of this business.")
        return user

    def validate(self, attrs):
        if self.instance and self.instance.status != Ticket.Status.RESOLVED and attrs.get("status") == Ticket.Status.RESOLVED:
            return attrs
        return attrs
