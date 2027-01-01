from unittest.mock import patch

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


class TicketWorkflowTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(email="owner@example.com", password="StrongPass123!")
        self.agent = User.objects.create_user(email="agent2@example.com", password="StrongPass123!")
        self.business = Business.objects.create(name="Ticket Workflow")
        Membership.objects.create(user=self.owner, business=self.business, role=Membership.Role.OWNER)
        Membership.objects.create(user=self.agent, business=self.business, role=Membership.Role.AGENT)
        self.client = APIClient()
        self.client.force_authenticate(self.owner)
        self.base = f"/api/businesses/{self.business.id}/tickets/"

    @patch("apps.tickets.views.analyze_complaint", side_effect=RuntimeError("AI provider unavailable"))
    def test_ticket_is_saved_when_ai_provider_is_unavailable(self, _mock_ai):
        response = self.client.post(self.base, {
            "customer_name": "A Customer", "subject": "Delivery delay", "description": "Order is late"
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["ai_analysis_status"], "unavailable")
        self.assertTrue(Ticket.objects.filter(business=self.business, subject="Delivery delay").exists())

    def test_ticket_can_be_assigned_and_resolved(self):
        ticket = Ticket.objects.create(
            business=self.business, customer_name="A Customer", subject="Payment issue", description="Payment failed"
        )
        response = self.client.patch(f"{self.base}{ticket.id}/", {
            "assigned_to": self.agent.id, "status": Ticket.Status.RESOLVED
        }, format="json")
        self.assertEqual(response.status_code, 200)
        ticket.refresh_from_db()
        self.assertEqual(ticket.assigned_to_id, self.agent.id)
        self.assertEqual(ticket.status, Ticket.Status.RESOLVED)
        self.assertIsNotNone(ticket.resolved_at)

    def test_agent_cannot_delete_ticket(self):
        ticket = Ticket.objects.create(
            business=self.business, customer_name="A Customer", subject="Keep ticket", description="Details"
        )
        self.client.force_authenticate(self.agent)
        response = self.client.delete(f"{self.base}{ticket.id}/")
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Ticket.objects.filter(id=ticket.id).exists())

    def test_inactive_membership_is_denied(self):
        Membership.objects.filter(user=self.owner, business=self.business).update(is_active=False)
        response = self.client.get(self.base)
        self.assertIn(response.status_code, (403, 404))
