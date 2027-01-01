from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.businesses.permissions import IsBusinessMember
from .services import build_business_insights

class BusinessInsightsView(APIView):
    permission_classes = [IsAuthenticated, IsBusinessMember]

    def get(self, request, business_id):
        raw_days = request.query_params.get("days", "30")
        try:
            days = int(raw_days)
        except (TypeError, ValueError):
            return Response({"days": ["Use an integer between 7 and 90."]}, status=400)
        if not 7 <= days <= 90:
            return Response({"days": ["Use an integer between 7 and 90."]}, status=400)
        return Response(build_business_insights(business_id, days))
