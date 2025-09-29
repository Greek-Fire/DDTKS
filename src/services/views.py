from rest_framework import filters, mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import DhcpSubnet, DnsRecord, DnsZone
from .serializers import DhcpSubnetSerializer, DnsRecordSerializer, DnsZoneSerializer


class DhcpSubnetViewSet(viewsets.ModelViewSet):
    queryset = DhcpSubnet.objects.all()
    serializer_class = DhcpSubnetSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'network', 'gateway']


class DnsZoneViewSet(viewsets.ModelViewSet):
    queryset = DnsZone.objects.prefetch_related('records').all()
    serializer_class = DnsZoneSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']

    @action(detail=True, methods=['get'])
    def records(self, request, pk: str | None = None) -> Response:
        zone = self.get_object()
        serializer = DnsRecordSerializer(zone.records.all(), many=True)
        return Response(serializer.data)


class DnsRecordViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = DnsRecordSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'value', 'zone__name']

    def get_queryset(self):
        queryset = DnsRecord.objects.select_related('zone').all()
        zone_name = self.request.query_params.get('zone__name')
        record_type = self.request.query_params.get('type')
        if zone_name:
            queryset = queryset.filter(zone__name=zone_name)
        if record_type:
            queryset = queryset.filter(type=record_type)
        return queryset
