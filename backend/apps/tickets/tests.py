from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from apps.businesses.models import Business, Membership
from .models import Ticket

User = get_user_model()

class TicketTenantIsolationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="agent@example.com", password="StrongPass123!")
        self.other_user = User.objects.create_user(email="other@example.com", password="StrongPass123!")
        self.business = Business.objects.create(name="Workspace A")
        self.other_business = Business.objects.create(name="Workspace B")
        Membership.objects.create(user=self.user, business=self.business, role=Membership.Role.AGENT)
        Membership.objects.create(user=self.other_user, business=self.other_business, role=Membership.Role.AGENT)
        self.ticket = Ticket.objects.create(business=self.other_business, customer_name="Customer", subject="Private ticket", description="Private details")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_member_cannot_read_another_business_ticket(self):
        response = self.client.get(f"/api/businesses/{self.business.id}/tickets/{self.ticket.id}/")
        self.assertEqual(response.status_code, 404)

    def test_member_list_is_scoped_to_their_business(self):
        response = self.client.get(f"/api/businesses/{self.business.id}/tickets/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])

    def test_cannot_assign_agent_from_another_business(self):
        response = self.client.post(f"/api/businesses/{self.business.id}/tickets/", {
            "customer_name": "Test Customer", "subject": "Test issue", "description": "Issue details",
            "assigned_to": self.other_user.id,
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("assigned_to", response.data)
