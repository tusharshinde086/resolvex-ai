from rest_framework import generics, permissions
from apps.businesses.permissions import IsBusinessMember
from .models import Customer
from .serializers import CustomerSerializer
class CustomerListCreateView(generics.ListCreateAPIView):
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessMember]
    def get_queryset(self):
        # Tenant scope is enforced server-side; never accept business_id from the body.
        return Customer.objects.filter(business_id=self.kwargs["business_id"])
    def perform_create(self, serializer):
        serializer.save(business_id=self.kwargs["business_id"])
