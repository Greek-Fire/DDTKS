"""Views for service configuration management."""
from __future__ import annotations

from django.forms.models import model_to_dict
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views import View

from .models import ServiceConfig
from .sync import apply_service_configuration


class ServiceConfigListView(View):
    """Return a serialized list of all service configurations."""

    def get(self, request: HttpRequest) -> JsonResponse:
        services = [
            serialize_service_config(obj)
            for obj in ServiceConfig.objects.order_by("service_type", "name")
        ]
        return JsonResponse({"results": services})


class ServiceConfigDetailView(View):
    """Return a serialized representation of a single service configuration."""

    def get(self, request: HttpRequest, pk: int) -> JsonResponse:
        service = get_object_or_404(ServiceConfig, pk=pk)
        return JsonResponse(serialize_service_config(service))


def apply_service_config(request: HttpRequest, pk: int) -> HttpResponse:
    """Trigger configuration rendering for a service."""

    if request.method != "POST":  # pragma: no cover - defensive branch
        return HttpResponse(status=405)

    service = get_object_or_404(ServiceConfig, pk=pk)
    apply_service_configuration(service)
    return JsonResponse(
        {
            "status": "applied",
            "service": serialize_service_config(service),
            "applied_at": timezone.now().isoformat(),
        }
    )


def serialize_service_config(service: ServiceConfig) -> dict[str, object]:
    data = model_to_dict(service)
    data.update(
        {
            "id": service.pk,
            "service_type_display": service.get_service_type_display(),
            "last_applied": service.last_applied.isoformat() if service.last_applied else None,
        }
    )
    return data
