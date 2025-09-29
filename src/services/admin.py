"""Admin registrations for infrastructure services."""
from django.contrib import admin

from . import models


@admin.register(models.ServiceConfig)
class ServiceConfigAdmin(admin.ModelAdmin):
    list_display = ("name", "service_type", "enabled", "config_path", "last_applied")
    list_filter = ("service_type", "enabled")
    search_fields = ("name", "config_path")


@admin.register(models.DhcpSubnet)
class DhcpSubnetAdmin(admin.ModelAdmin):
    list_display = (
        "service",
        "network",
        "netmask",
        "range_start",
        "range_end",
        "router",
        "next_server",
    )
    search_fields = ("network", "range_start", "range_end")


class DnsRecordInline(admin.TabularInline):
    model = models.DnsRecord
    extra = 1


@admin.register(models.DnsZone)
class DnsZoneAdmin(admin.ModelAdmin):
    list_display = ("service", "name", "zone_file", "allow_updates")
    search_fields = ("name", "zone_file")
    inlines = [DnsRecordInline]


@admin.register(models.KickstartProfile)
class KickstartProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "service", "file_path")
    search_fields = ("name", "file_path")


@admin.register(models.TftpArtifact)
class TftpArtifactAdmin(admin.ModelAdmin):
    list_display = ("service", "relative_path", "source", "checksum")
    search_fields = ("relative_path", "source")
