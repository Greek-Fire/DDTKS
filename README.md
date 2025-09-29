# DDTKS - Django Driven TFTP Kickstart Suite

DDTKS provides an opinionated reference architecture for automating Red Hat Enterprise Linux (RHEL) network installations using DHCP, DNS, Kickstart, and TFTP services orchestrated by a Django/PostgreSQL control plane. The repository contains:

* A Django project capable of modeling PXE/Kickstart infrastructure metadata and rendering configuration files.
* Podman Compose assets that launch RHEL Universal Base Image (UBI) containers for DHCP (ISC), DNS (BIND), TFTP, Kickstart (Apache HTTPD), PostgreSQL, and the Django API itself.
* Example configuration files that mirror a small on-premises provisioning lab (192.168.100.0/24).

> **Note:** The provided images use Red Hat UBI 9, which are redistributable RHEL-based container images that do not require a subscription for basic use. Attach your own subscription if you need access to additional repositories.

## Repository layout

```
compose/               # podman-compose.yml definition for local testing
config/                # Example DHCP/DNS/TFTP/Kickstart configuration files
containerfiles/        # Build instructions for the service containers
src/                   # Django project source code
```

## Running the stack with Podman

1. Ensure Podman and podman-compose are installed on a RHEL-compatible host.
2. Clone the repository and change into the `compose/` directory.
3. Build and launch the services:

   ```bash
   podman-compose -f podman-compose.yml up --build
   ```

   The Django API will be available on port 8000, and the infrastructure services will bind to the host network (requires root privileges).

4. Create and apply initial migrations:

   ```bash
   podman exec -it compose-django-1 /opt/ddtks/manage.py migrate
   podman exec -it compose-django-1 /opt/ddtks/manage.py createsuperuser
   ```

5. Access the Django admin interface at `http://localhost:8000/admin/` to define service metadata. Trigger configuration rendering via the API endpoint `POST /api/services/<id>/apply/`.

## Django data model overview

The Django app focuses on describing the artifacts required to stand up a PXE/Kickstart environment:

* `ServiceConfig` – top-level objects representing DHCP, DNS, TFTP, or Kickstart services. Each entry tracks file paths and timestamps for when configuration was last applied.
* `DhcpSubnet` – IP ranges and boot options exposed by the DHCP server.
* `DnsZone` and `DnsRecord` – forward and reverse zone definitions managed by BIND.
* `TftpArtifact` – metadata about bootloader and kernel/initrd binaries exposed via TFTP.
* `KickstartProfile` – Kickstart scripts for unattended RHEL installations.

When the `apply` API is called, rendered configuration files are written into the volume shared with the infrastructure containers (default `/opt/config`).

## Extending the proof of concept

* Integrate with Ansible or Red Hat Satellite to synchronize packages into the Kickstart content directories.
* Replace the simple JSON API with Django REST Framework for richer validation and RBAC.
* Add Celery workers to perform idempotent configuration deployments and service restarts after the files are rendered.
* Incorporate TLS termination and authentication in front of the Django service for production readiness.
