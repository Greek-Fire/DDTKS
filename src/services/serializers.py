from __future__ import annotations

from typing import Any

from django.db import transaction
from rest_framework import serializers

from .models import DhcpSubnet, DnsRecord, DnsZone


class DhcpSubnetSerializer(serializers.ModelSerializer):
    class Meta:
        model = DhcpSubnet
        fields = ['id', 'name', 'network', 'prefix_length', 'gateway', 'description']

    def validate_prefix_length(self, value: int) -> int:
        if not (0 <= value <= 32):
            raise serializers.ValidationError('Prefix length must be between 0 and 32.')
        return value

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        network = attrs.get('network', getattr(self.instance, 'network', None))
        gateway = attrs.get('gateway', getattr(self.instance, 'gateway', None))
        if gateway and network:
            network_octets = list(map(int, network.split('.')))
            gateway_octets = list(map(int, gateway.split('.')))
            if network_octets[0] != gateway_octets[0]:
                raise serializers.ValidationError(
                    {'gateway': 'Gateway address must be in the same classful network as the subnet.'}
                )
        return attrs


class BaseDnsRecordSerializer(serializers.ModelSerializer):
    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        record_type = attrs.get('type', getattr(self.instance, 'type', None))
        priority = attrs.get('priority', getattr(self.instance, 'priority', None))
        zone = attrs.get('zone', getattr(self.instance, 'zone', None)) if 'zone' in attrs or hasattr(self.instance, 'zone') else None
        if zone is None and 'zone' in self.fields:
            raise serializers.ValidationError({'zone': 'A DNS zone must be specified.'})
        if record_type == DnsRecord.RecordType.MX and priority is None:
            raise serializers.ValidationError({'priority': 'MX records require a priority value.'})
        if record_type != DnsRecord.RecordType.MX and priority is not None:
            raise serializers.ValidationError({'priority': 'Only MX records may define a priority.'})
        return attrs


class DnsRecordSerializer(BaseDnsRecordSerializer):
    zone = serializers.PrimaryKeyRelatedField(queryset=DnsZone.objects.all())

    class Meta:
        model = DnsRecord
        fields = ['id', 'zone', 'name', 'type', 'value', 'ttl', 'priority']


class DnsRecordNestedSerializer(BaseDnsRecordSerializer):
    class Meta:
        model = DnsRecord
        fields = ['id', 'name', 'type', 'value', 'ttl', 'priority']


class DnsZoneSerializer(serializers.ModelSerializer):
    records = DnsRecordNestedSerializer(many=True, required=False)

    class Meta:
        model = DnsZone
        fields = ['id', 'name', 'ttl', 'description', 'records']

    def _save_records(self, zone: DnsZone, records_data: list[dict[str, Any]]) -> None:
        existing = {record.id: record for record in zone.records.all()}
        seen_ids: set[int] = set()

        for record_data in records_data:
            record_id = record_data.get('id')
            record_payload = {**record_data, 'zone': zone}
            if record_id and record_id in existing:
                record = existing[record_id]
                for attr, value in record_payload.items():
                    if attr == 'id':
                        continue
                    setattr(record, attr, value)
                record.full_clean()
                record.save()
                seen_ids.add(record_id)
            else:
                record = DnsRecord(**{k: v for k, v in record_payload.items() if k != 'id'})
                record.full_clean()
                record.save()
                if record.id:
                    seen_ids.add(record.id)

        for record in zone.records.exclude(id__in=seen_ids):
            record.delete()

    @transaction.atomic
    def create(self, validated_data: dict[str, Any]) -> DnsZone:
        records_data = validated_data.pop('records', [])
        zone = super().create(validated_data)
        if records_data:
            self._save_records(zone, records_data)
        return zone

    @transaction.atomic
    def update(self, instance: DnsZone, validated_data: dict[str, Any]) -> DnsZone:
        records_data = validated_data.pop('records', None)
        zone = super().update(instance, validated_data)
        if records_data is not None:
            self._save_records(zone, records_data)
        return zone
