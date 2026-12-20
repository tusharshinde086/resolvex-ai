from django.contrib import admin
from .models import Ticket

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("subject", "business", "customer_name", "priority", "status", "assigned_to", "sla_due_at", "created_at")
    list_filter = ("status", "priority", "sentiment", "business")
    search_fields = ("subject", "customer_name", "customer_email", "description")
    readonly_fields = ("id", "created_at", "updated_at", "resolved_at")
