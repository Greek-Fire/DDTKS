"""API endpoints for managing infrastructure services."""
from django.urls import path

from . import views

urlpatterns = [
    path("", views.ServiceConfigListView.as_view(), name="serviceconfig-list"),
    path("<int:pk>/", views.ServiceConfigDetailView.as_view(), name="serviceconfig-detail"),
    path("<int:pk>/apply/", views.apply_service_config, name="serviceconfig-apply"),
]
