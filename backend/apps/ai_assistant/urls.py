from django.urls import path
from .views import BusinessAIChatView, BusinessInteractionAnalyticsView, ComplaintAnalysisView
urlpatterns=[
    path("chat/",BusinessAIChatView.as_view(),name="ai-chat"),
    path("analyze-complaint/",ComplaintAnalysisView.as_view(),name="analyze-complaint"),
    path("analytics/",BusinessInteractionAnalyticsView.as_view(),name="ai-interaction-analytics"),
]
