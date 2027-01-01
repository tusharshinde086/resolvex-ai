from django.urls import path
from .views import BusinessInsightsView

urlpatterns = [path("", BusinessInsightsView.as_view(), name="business-insights")]
