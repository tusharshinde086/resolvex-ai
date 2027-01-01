from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    return Response({"status": "ok", "service": "ResolveX AI API"})

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/businesses/", include("apps.businesses.urls")),
    path("api/businesses/<uuid:business_id>/", include("apps.customers.urls")),
    path("api/businesses/<uuid:business_id>/ai/", include("apps.ai_assistant.urls")),
    path("api/businesses/<uuid:business_id>/knowledge/", include("apps.knowledge_base.urls")),
    path("api/businesses/<uuid:business_id>/tickets/", include("apps.tickets.urls")),
    path("api/businesses/<uuid:business_id>/insights/", include("apps.insights.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
