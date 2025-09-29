"""Database models describing DHCP, DNS, TFTP, and Kickstart automation."""
from __future__ import annotations

from django.db import models


class ServiceConfig(models.Model):
    """High level metadata for a managed infrastructure service."""

    class ServiceType(models.TextChoices):
        DHCP = "dhcp", "DHCP"
        DNS = "dns", "DNS"
        TFTP = "tftp", "TFTP"
        KICKSTART = "kickstart", "Kickstart"

    name = models.CharField(max_length=64, unique=True)
    service_type = models.CharField(max_length=16, choices=ServiceType.choices)
    enabled = models.BooleanField(default=True)
    config_path = models.CharField(
        max_length=255,
        help_text="Absolute path to the generated configuration file inside the container.",
    )
    last_applied = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["service_type", "name"]

    def __str__(self) -> str:  # pragma: no cover - human readable only
        return f"{self.get_service_type_display()} - {self.name}"


class DhcpSubnet(models.Model):
    """Represents a DHCP subnet served by the environment."""

    service = models.ForeignKey(
        ServiceConfig,
        on_delete=models.CASCADE,
        related_name="dhcp_subnets",
        limit_choices_to={"service_type": ServiceConfig.ServiceType.DHCP},
    )
    network = models.GenericIPAddressField(protocol="IPv4")
    netmask = models.GenericIPAddressField(protocol="IPv4")
    range_start = models.GenericIPAddressField(protocol="IPv4")
    range_end = models.GenericIPAddressField(protocol="IPv4")
    router = models.GenericIPAddressField(protocol="IPv4")
    dns_servers = models.CharField(max_length=255, help_text="Comma separated DNS servers")
    next_server = models.GenericIPAddressField(protocol="IPv4")
    boot_filename = models.CharField(max_length=128, default="pxelinux.0")

    class Meta:
        unique_together = ("service", "network", "netmask")
        ordering = ["network"]

    def __str__(self) -> str:  # pragma: no cover - human readable only
        return f"{self.network}/{self.netmask}"


class DnsZone(models.Model):
    """A DNS zone served by named."""

    service = models.ForeignKey(
        ServiceConfig,
        on_delete=models.CASCADE,
        related_name="dns_zones",
        limit_choices_to={"service_type": ServiceConfig.ServiceType.DNS},
    )
    name = models.CharField(max_length=255)
    zone_file = models.CharField(max_length=255)
    allow_updates = models.BooleanField(default=False)

    class Meta:
        unique_together = ("service", "name")
        ordering = ["name"]

    def __str__(self) -> str:  # pragma: no cover - human readable only
        return self.name


class DnsRecord(models.Model):
    """Individual record stored in a DNS zone."""

    zone = models.ForeignKey(DnsZone, on_delete=models.CASCADE, related_name="records")
    name = models.CharField(max_length=255)
    record_type = models.CharField(max_length=8)
    value = models.CharField(max_length=255)
    ttl = models.PositiveIntegerField(default=3600)
    priority = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["zone", "name"]

    def __str__(self) -> str:  # pragma: no cover - human readable only
        return f"{self.name} {self.record_type} {self.value}"


class KickstartProfile(models.Model):
    """Kickstart profile metadata."""

    service = models.ForeignKey(
        ServiceConfig,
        on_delete=models.CASCADE,
        related_name="kickstart_profiles",
        limit_choices_to={"service_type": ServiceConfig.ServiceType.KICKSTART},
    )
    name = models.CharField(max_length=64, unique=True)
    description = models.TextField(blank=True)
    file_path = models.CharField(max_length=255)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:  # pragma: no cover
        return self.name


class TftpArtifact(models.Model):
    """Metadata for artifacts exposed via TFTP."""

    service = models.ForeignKey(
        ServiceConfig,
        on_delete=models.CASCADE,
        related_name="tftp_artifacts",
        limit_choices_to={"service_type": ServiceConfig.ServiceType.TFTP},
    )
    relative_path = models.CharField(max_length=255)
    source = models.CharField(max_length=255, help_text="Where the artifact originates (URL, local path, etc.)")
    checksum = models.CharField(max_length=128, blank=True)

    class Meta:
        unique_together = ("service", "relative_path")
        ordering = ["relative_path"]

    def __str__(self) -> str:  # pragma: no cover
        return self.relative_path
