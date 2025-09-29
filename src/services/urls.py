from rest_framework import routers

from .views import DhcpSubnetViewSet, DnsRecordViewSet, DnsZoneViewSet

router = routers.DefaultRouter()
router.register(r'dhcp/subnets', DhcpSubnetViewSet, basename='dhcp-subnet')
router.register(r'dns/zones', DnsZoneViewSet, basename='dns-zone')
router.register(r'dns/records', DnsRecordViewSet, basename='dns-record')

urlpatterns = router.urls
