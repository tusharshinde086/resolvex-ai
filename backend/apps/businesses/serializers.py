from rest_framework import serializers
from .models import Business, Membership, Department
from apps.accounts.serializers import UserSerializer

class BusinessSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    class Meta:
        model = Business
        fields = ["id", "name", "business_type", "website", "support_email", "timezone", "created_at", "role"]
    def get_role(self, obj):
        request = self.context.get("request")
        membership = Membership.objects.filter(user=request.user, business=obj, is_active=True).first() if request else None
        return membership.role if membership else None

class MembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True)
    class Meta:
        model = Membership
        fields = ["id", "user", "user_id", "role", "is_active", "joined_at"]
        read_only_fields = ["id", "is_active", "joined_at"]
    def validate(self, attrs):
        request = self.context.get("request")
        business_id = self.context.get("view").kwargs.get("business_id") if self.context.get("view") else None
        if request and business_id:
            actor = Membership.objects.filter(user=request.user, business_id=business_id, is_active=True).first()
            requested_role = attrs.get("role", Membership.Role.AGENT)
            # Owners may invite admins or agents. Admins may invite agents only.
            if requested_role == Membership.Role.OWNER:
                raise serializers.ValidationError({"role": "Owner membership cannot be assigned through this endpoint."})
            if requested_role == Membership.Role.ADMIN and (not actor or actor.role != Membership.Role.OWNER):
                raise serializers.ValidationError({"role": "Only the business owner can assign the admin role."})
        return attrs

    def validate_user_id(self, value):
        from django.contrib.auth import get_user_model
        if not get_user_model().objects.filter(id=value).exists():
            raise serializers.ValidationError("User not found.")
        return value

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "name", "description", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]
