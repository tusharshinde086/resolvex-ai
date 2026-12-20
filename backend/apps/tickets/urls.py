from django.urls import path
from .views import TicketListCreateView, TicketDetailView, BusinessAgentsView
urlpatterns = [
    path("", TicketListCreateView.as_view(), name="ticket-list-create"),
    path("agents/", BusinessAgentsView.as_view(), name="ticket-agents"),
    path("<uuid:ticket_id>/", TicketDetailView.as_view(), name="ticket-detail"),
]
