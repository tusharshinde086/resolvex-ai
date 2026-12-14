from rest_framework.permissions import BasePermission
from .models import Membership

class IsBusinessMember(BasePermission):
    """Requires a valid active membership in the business identified by the URL."""
    def has_permission(self, request, view):
        business_id = view.kwargs.get("business_id")
        if not business_id or not request.user or not request.user.is_authenticated:
            return False
        return Membership.objects.filter(user=request.user, business_id=business_id,
                                         is_active=True, business__is_active=True).exists()

class IsBusinessAdmin(BasePermission):
    def has_permission(self, request, view):
        business_id = view.kwargs.get("business_id")
        return bool(business_id and request.user.is_authenticated and Membership.objects.filter(
            user=request.user, business_id=business_id, is_active=True,
            role__in=[Membership.Role.OWNER, Membership.Role.ADMIN]).exists())
