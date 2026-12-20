import uuid
from datetime import timedelta
from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.businesses.models import Business

class Ticket(models.Model):
    class Status(models.TextChoices):
        OPEN = "Open", "Open"
        IN_PROGRESS = "In Progress", "In Progress"
        PENDING = "Pending", "Pending"
        RESOLVED = "Resolved", "Resolved"

    class Priority(models.TextChoices):
        LOW = "Low", "Low"
        MEDIUM = "Medium", "Medium"
        HIGH = "High", "High"
        CRITICAL = "Critical", "Critical"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="tickets")
    customer_name = models.CharField(max_length=160)
    customer_email = models.EmailField(blank=True)
    subject = models.CharField(max_length=220)
    description = models.TextField()
    category = models.CharField(max_length=80, default="Other")
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    sentiment = models.CharField(max_length=20, default="Neutral")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    channel = models.CharField(max_length=40, default="Dashboard")
    ai_summary = models.TextField(blank=True)
    suggested_reply = models.TextField(blank=True)
    needs_human_review = models.BooleanField(default=True)
    ai_analysis_status = models.CharField(max_length=20, default="not_requested")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_resolvex_tickets")
    sla_due_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="created_resolvex_tickets")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["business", "status"]), models.Index(fields=["business", "priority"]), models.Index(fields=["business", "created_at"])]

    def save(self, *args, **kwargs):
        if not self.sla_due_at and self.status != self.Status.RESOLVED:
            hours = {self.Priority.CRITICAL: 4, self.Priority.HIGH: 12, self.Priority.MEDIUM: 24, self.Priority.LOW: 72}
            self.sla_due_at = timezone.now() + timedelta(hours=hours.get(self.priority, 24))
        if self.status == self.Status.RESOLVED and not self.resolved_at:
            self.resolved_at = timezone.now()
        elif self.status != self.Status.RESOLVED:
            self.resolved_at = None
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        return bool(self.sla_due_at and self.status != self.Status.RESOLVED and self.sla_due_at < timezone.now())

    def __str__(self):
        return f"{self.subject} ({self.id})"
