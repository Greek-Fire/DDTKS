# DHCP and DNS API Usage

The network services module exposes REST endpoints for managing DHCP subnets and DNS zones/records.

## DHCP Subnets

- **List/Create**: `GET/POST /api/dhcp/subnets/`
- **Retrieve/Update/Delete**: `GET/PATCH/PUT/DELETE /api/dhcp/subnets/{id}/`

### Example request

```http
POST /api/dhcp/subnets/
Content-Type: application/json

{
  "name": "Office LAN",
  "network": "192.168.10.0",
  "prefix_length": 24,
  "gateway": "192.168.10.1",
  "description": "Primary office network"
}
```

## DNS Zones with Nested Records

- **List/Create**: `GET/POST /api/dns/zones/`
- **Retrieve/Update/Delete**: `GET/PATCH/PUT/DELETE /api/dns/zones/{id}/`
- **List Records**: `GET /api/dns/zones/{id}/records/`

Send a `records` array to create or replace the zone's records in one request.

```http
PATCH /api/dns/zones/3/
Content-Type: application/json

{
  "records": [
    {"id": 10, "name": "@", "type": "A", "value": "203.0.113.11"},
    {"name": "www", "type": "CNAME", "value": "example.com"}
  ]
}
```

## Individual DNS Records

- **List/Create**: `GET/POST /api/dns/records/`
- **Retrieve/Update/Delete**: `GET/PATCH/PUT/DELETE /api/dns/records/{id}/`
- Filter by zone or type with `?zone__name=` and `?type=` query parameters.

## Front-end integration

Forms can POST JSON payloads directly to the above endpoints. The DRF browsable API is enabled, allowing administrators to interactively manage DHCP/DNS entries without additional UI work.
