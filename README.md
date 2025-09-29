# DDTKS Network Services

This project provides a lightweight Django application for managing DHCP subnets and DNS zones/records.

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/manage.py migrate
python src/manage.py runserver
```

Navigate to `http://localhost:8000/api/` to explore the browsable API.

## Managing DHCP/DNS settings

- **DHCP Subnets**: Create and maintain subnets at `/api/dhcp/subnets/`. Each subnet stores its CIDR, optional gateway, and description.
- **DNS Zones**: Manage zones and their nested records via `/api/dns/zones/`. Send a `records` array to create, update, or delete associated records in a single request.
- **DNS Records**: Work with individual records at `/api/dns/records/`. Filter by `zone__name` or `type` query parameters.

Administrators can use the Django admin (`/admin/`) or the API endpoints directly from the DRF browsable interface. Detailed request examples are documented in [docs/services_api.md](docs/services_api.md).

## Running tests

```bash
python src/manage.py test
```
