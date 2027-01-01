from datetime import timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from apps.businesses.models import Business, Membership
from apps.tickets.models import Ticket
from .services import build_business_insights

class BusinessInsightsServiceTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(email="insights@example.com", password="test-pass-123")
        self.business = Business.objects.create(name="Insights Test")
        Membership.objects.create(user=self.user, business=self.business, role=Membership.Role.OWNER)

    def test_insights_are_scoped_to_business(self):
        Ticket.objects.create(business=self.business, customer_name="A", subject="Late delivery",
                              description="Delivery did not arrive", category="Delivery", priority="High",
                              sentiment="Negative", status="Open", sla_due_at=timezone.now() - timedelta(hours=1))
        other = Business.objects.create(name="Other business")
        Ticket.objects.create(business=other, customer_name="B", subject="Other", description="Other issue",
                              category="Billing", priority="Low", sentiment="Positive")
        data = build_business_insights(self.business.id, 30)
        self.assertEqual(data["summary"]["all_time_tickets"], 1)
        self.assertEqual(data["summary"]["overdue_tickets"], 1)
        self.assertEqual(data["top_issues"][0]["category"], "Delivery")
        self.assertTrue(any(item["severity"] == "high" for item in data["recommendations"]))

    def test_empty_business_returns_safe_summary(self):
        data = build_business_insights(self.business.id, 30)
        self.assertEqual(data["summary"]["all_time_tickets"], 0)
        self.assertEqual(data["summary"]["resolution_rate"], 0)
        self.assertTrue(data["recommendations"])
