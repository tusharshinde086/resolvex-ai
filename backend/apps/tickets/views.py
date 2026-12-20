import logging
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.businesses.models import Business, Membership
from apps.businesses.permissions import IsBusinessMember
from apps.ai_assistant.services import analyze_complaint
from .models import Ticket
from .serializers import TicketSerializer

logger = logging.getLogger(__name__)

class TicketListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsBusinessMember]

    def get_business(self, business_id, user):
        return get_object_or_404(Business.objects.filter(is_active=True, memberships__user=user, memberships__is_active=True), id=business_id)

    def get(self, request, business_id):
        self.get_business(business_id, request.user)
        qs = Ticket.objects.filter(business_id=business_id).select_related("assigned_to")
        status_filter = request.query_params.get("status")
        priority_filter = request.query_params.get("priority")
        search = request.query_params.get("search", "").strip()
        if status_filter and status_filter != "All": qs = qs.filter(status=status_filter)
        if priority_filter and priority_filter != "All": qs = qs.filter(priority=priority_filter)
        if search: qs = qs.filter(Q(subject__icontains=search) | Q(customer_name__icontains=search) | Q(description__icontains=search))
        return Response(TicketSerializer(qs[:500], many=True).data)

    def post(self, request, business_id):
        business = self.get_business(business_id, request.user)
        data = request.data.copy()
        serializer = TicketSerializer(data=data, context={"request": request, "view": self})
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save(business=business, created_by=request.user)
        try:
            result = analyze_complaint(f"Subject: {ticket.subject}\nDescription: {ticket.description}")
            ticket.category = result["category"]
            ticket.priority = result["priority"]
            ticket.sentiment = result["sentiment"]
            ticket.ai_summary = result["summary"]
            ticket.suggested_reply = result["suggested_reply"]
            ticket.needs_human_review = result["needs_human_review"]
            ticket.ai_analysis_status = "completed"
            ticket.sla_due_at = None
            ticket.save()
        except Exception as exc:
            logger.warning("Ticket %s created without AI analysis: %s", ticket.id, exc)
            ticket.ai_analysis_status = "unavailable"
            ticket.save(update_fields=["ai_analysis_status", "updated_at"])
        return Response(TicketSerializer(ticket).data, status=status.HTTP_201_CREATED)

class TicketDetailView(APIView):
    permission_classes = [IsAuthenticated, IsBusinessMember]

    def get_ticket(self, business_id, ticket_id):
        return get_object_or_404(Ticket.objects.select_related("assigned_to").filter(business_id=business_id), id=ticket_id)

    def get(self, request, business_id, ticket_id):
        return Response(TicketSerializer(self.get_ticket(business_id, ticket_id)).data)

    def patch(self, request, business_id, ticket_id):
        ticket = self.get_ticket(business_id, ticket_id)
        serializer = TicketSerializer(ticket, data=request.data, partial=True, context={"request": request, "view": self})
        serializer.is_valid(raise_exception=True)
        changed_priority = "priority" in serializer.validated_data and serializer.validated_data["priority"] != ticket.priority
        reopening = ticket.status == Ticket.Status.RESOLVED and serializer.validated_data.get("status", ticket.status) != Ticket.Status.RESOLVED
        if changed_priority or reopening:
            ticket.sla_due_at = None
        ticket = serializer.save()
        if changed_priority or reopening:
            ticket.save(update_fields=["sla_due_at", "updated_at"])
        return Response(TicketSerializer(ticket).data)

    def delete(self, request, business_id, ticket_id):
        membership = Membership.objects.filter(user=request.user, business_id=business_id, is_active=True).first()
        if not membership or membership.role not in [Membership.Role.OWNER, Membership.Role.ADMIN]:
            return Response({"detail": "Only business owners and admins can delete tickets."}, status=status.HTTP_403_FORBIDDEN)
        self.get_ticket(business_id, ticket_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class BusinessAgentsView(APIView):
    permission_classes = [IsAuthenticated, IsBusinessMember]
    def get(self, request, business_id):
        members = Membership.objects.filter(business_id=business_id, is_active=True, business__is_active=True).select_related("user")
        return Response([{"id": m.user_id, "name": m.user.get_full_name() or m.user.email, "email": m.user.email, "role": m.role} for m in members])
