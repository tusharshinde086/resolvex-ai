from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied
from .models import Business, Membership, Department
from .serializers import BusinessSerializer, MembershipSerializer, DepartmentSerializer
from .permissions import IsBusinessMember, IsBusinessAdmin

class MyBusinessesView(generics.ListAPIView):
    serializer_class = BusinessSerializer
    def get_queryset(self):
        return Business.objects.filter(memberships__user=self.request.user, memberships__is_active=True, is_active=True).distinct()

class BusinessDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = BusinessSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessMember]
    def get_queryset(self):
        return Business.objects.filter(memberships__user=self.request.user, memberships__is_active=True)
    def get_object(self):
        return get_object_or_404(self.get_queryset(), id=self.kwargs["business_id"])
    def update(self, request, *args, **kwargs):
        membership = Membership.objects.get(user=request.user, business_id=self.kwargs["business_id"], is_active=True)
        if membership.role not in [Membership.Role.OWNER, Membership.Role.ADMIN]:
            raise PermissionDenied("Only business owners and admins can update business settings.")
        return super().update(request, *args, **kwargs)

class MembershipListCreateView(generics.ListCreateAPIView):
    serializer_class = MembershipSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessAdmin]
    def get_queryset(self):
        return Membership.objects.filter(business_id=self.kwargs["business_id"]).select_related("user")
    def perform_create(self, serializer):
        serializer.save(business_id=self.kwargs["business_id"])

class DepartmentListCreateView(generics.ListCreateAPIView):
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessMember]
    def get_queryset(self):
        return Department.objects.filter(business_id=self.kwargs["business_id"], is_active=True)
    def perform_create(self, serializer):
        membership = Membership.objects.get(user=self.request.user, business_id=self.kwargs["business_id"], is_active=True)
        if membership.role not in [Membership.Role.OWNER, Membership.Role.ADMIN]:
            raise PermissionDenied("Only owners and admins can create departments.")
        serializer.save(business_id=self.kwargs["business_id"])
