from django.urls import path
from .views import MyBusinessesView, BusinessDetailView, MembershipListCreateView, DepartmentListCreateView, CreateBusinessView
urlpatterns = [
    path("create/", CreateBusinessView.as_view(), name="business-create"),
    path("mine/", MyBusinessesView.as_view(), name="my-businesses"),
    path("<uuid:business_id>/", BusinessDetailView.as_view(), name="business-detail"),
    path("<uuid:business_id>/members/", MembershipListCreateView.as_view(), name="business-members"),
    path("<uuid:business_id>/departments/", DepartmentListCreateView.as_view(), name="business-departments"),
]
