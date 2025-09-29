from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _


class DhcpSubnet(models.Model):
    name = models.CharField(max_length=100, unique=True)
    network = models.GenericIPAddressField(protocol='IPv4')
    prefix_length = models.PositiveIntegerField()
    gateway = models.GenericIPAddressField(protocol='IPv4', blank=True, null=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['network', 'prefix_length']

    def clean(self) -> None:
        if not (0 <= self.prefix_length <= 32):
            raise ValidationError({'prefix_length': _('Prefix length must be between 0 and 32.')})

    def __str__(self) -> str:  # pragma: no cover - trivial representation
        return f"{self.network}/{self.prefix_length}"


class DnsZone(models.Model):
    name = models.CharField(max_length=255, unique=True)
    ttl = models.PositiveIntegerField(default=3600)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self) -> str:  # pragma: no cover - trivial representation
        return self.name


class DnsRecord(models.Model):
    class RecordType(models.TextChoices):
        A = 'A', _('A')
        AAAA = 'AAAA', _('AAAA')
        CNAME = 'CNAME', _('CNAME')
        MX = 'MX', _('MX')
        TXT = 'TXT', _('TXT')
        NS = 'NS', _('NS')

    zone = models.ForeignKey(DnsZone, related_name='records', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=10, choices=RecordType.choices)
    value = models.CharField(max_length=255)
    ttl = models.PositiveIntegerField(blank=True, null=True)
    priority = models.PositiveIntegerField(blank=True, null=True)

    class Meta:
        ordering = ['zone', 'name']
        unique_together = ('zone', 'name', 'type', 'value')

    def clean(self) -> None:
        if self.type == self.RecordType.MX and self.priority is None:
            raise ValidationError({'priority': _('MX records require a priority.')})
        if self.type != self.RecordType.MX and self.priority is not None:
            raise ValidationError({'priority': _('Only MX records may define a priority.')})

    def __str__(self) -> str:  # pragma: no cover - trivial representation
        return f"{self.name}.{self.zone.name} {self.type} {self.value}"
