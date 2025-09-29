from django.contrib import admin

from .models import DhcpSubnet, DnsRecord, DnsZone


@admin.register(DhcpSubnet)
class DhcpSubnetAdmin(admin.ModelAdmin):
    list_display = ('name', 'network', 'prefix_length', 'gateway')
    search_fields = ('name', 'network', 'gateway')


class DnsRecordInline(admin.TabularInline):
    model = DnsRecord
    extra = 1


@admin.register(DnsZone)
class DnsZoneAdmin(admin.ModelAdmin):
    list_display = ('name', 'ttl')
    search_fields = ('name',)
    inlines = [DnsRecordInline]


@admin.register(DnsRecord)
class DnsRecordAdmin(admin.ModelAdmin):
    list_display = ('zone', 'name', 'type', 'value', 'ttl', 'priority')
    list_filter = ('type', 'zone')
    search_fields = ('name', 'value')
