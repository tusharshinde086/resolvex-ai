from django.urls import path
from .views import BusinessAIChatView, ComplaintAnalysisView
urlpatterns=[path("chat/",BusinessAIChatView.as_view(),name="ai-chat"),path("analyze-complaint/",ComplaintAnalysisView.as_view(),name="analyze-complaint")]
