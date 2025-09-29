from __future__ import annotations

import json

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from services.models import DhcpSubnet, DnsRecord, DnsZone


class DhcpSubnetViewSetTests(APITestCase):
    def test_crud_flow(self) -> None:
        list_url = reverse('dhcp-subnet-list')
        payload = {
            'name': 'Office LAN',
            'network': '192.168.10.0',
            'prefix_length': 24,
            'gateway': '192.168.10.1',
            'description': 'Primary office network',
        }
        response = self.client.post(list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        subnet_id = response.data['id']
        subnet = DhcpSubnet.objects.get(pk=subnet_id)
        self.assertEqual(subnet.name, payload['name'])

        detail_url = reverse('dhcp-subnet-detail', args=[subnet_id])
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['network'], '192.168.10.0')

        response = self.client.patch(detail_url, {'prefix_length': 25}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        subnet.refresh_from_db()
        self.assertEqual(subnet.prefix_length, 25)

        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(DhcpSubnet.objects.count(), 0)


class DnsZoneViewSetTests(APITestCase):
    def test_zone_with_nested_records(self) -> None:
        list_url = reverse('dns-zone-list')
        payload = {
            'name': 'example.com',
            'ttl': 7200,
            'records': [
                {'name': '@', 'type': 'A', 'value': '203.0.113.10', 'ttl': 7200},
                {'name': 'mail', 'type': 'MX', 'value': 'mail.example.com', 'priority': 10},
            ],
        }
        response = self.client.post(list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        zone_id = response.data['id']

        zone = DnsZone.objects.get(pk=zone_id)
        self.assertEqual(zone.records.count(), 2)

        detail_url = reverse('dns-zone-detail', args=[zone_id])
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['records']), 2)

        updated_payload = {
            'records': [
                {'id': response.data['records'][0]['id'], 'name': '@', 'type': 'A', 'value': '203.0.113.11'},
                {'name': 'www', 'type': 'CNAME', 'value': 'example.com'},
            ]
        }
        response = self.client.patch(detail_url, json.dumps(updated_payload), content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        zone.refresh_from_db()
        records = list(zone.records.order_by('name').values_list('name', 'type', 'value'))
        self.assertEqual(records, [('@', 'A', '203.0.113.11'), ('www', 'CNAME', 'example.com')])

    def test_zone_records_action(self) -> None:
        zone = DnsZone.objects.create(name='example.net')
        DnsRecord.objects.create(zone=zone, name='@', type='A', value='198.51.100.5')

        url = reverse('dns-zone-records', args=[zone.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['value'], '198.51.100.5')


class DnsRecordViewSetTests(APITestCase):
    def setUp(self) -> None:
        self.zone = DnsZone.objects.create(name='nested.test')

    def test_create_and_filter_records(self) -> None:
        list_url = reverse('dns-record-list')
        payload = {
            'zone': self.zone.id,
            'name': 'www',
            'type': 'A',
            'value': '192.0.2.55',
        }
        response = self.client.post(list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        response = self.client.get(list_url, {'zone__name': 'nested.test'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['value'], '192.0.2.55')

    def test_validation_for_mx_priority(self) -> None:
        list_url = reverse('dns-record-list')
        payload = {
            'zone': self.zone.id,
            'name': 'mail',
            'type': 'MX',
            'value': 'mail.nested.test',
        }
        response = self.client.post(list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('priority', response.data)
