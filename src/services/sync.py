"""Utilities to render service configuration files from the database state."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, Tuple

from django.conf import settings
from django.utils import timezone

from .models import ServiceConfig


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def render_dhcp_config(service: ServiceConfig) -> str:
    lines = [
        "default-lease-time 600;",
        "max-lease-time 7200;",
        "authoritative;",
        "log-facility local7;",
        "",
    ]
    for subnet in service.dhcp_subnets.all():
        lines.extend(
            [
                f"subnet {subnet.network} netmask {subnet.netmask} {{",
                f"  range {subnet.range_start} {subnet.range_end};",
                f"  option routers {subnet.router};",
                f"  option subnet-mask {subnet.netmask};",
                f"  option domain-name-servers {subnet.dns_servers};",
                f"  next-server {subnet.next_server};",
                f"  filename \"{subnet.boot_filename}\";",
                "}",
                "",
            ]
        )
    return "\n".join(lines).strip() + "\n"


def render_dns_config(service: ServiceConfig) -> Tuple[str, Dict[Path, str]]:
    config_lines = [
        "options {",
        f"    directory \"{settings.DNS_CONFIG_ROOT}\";",
        "    listen-on port 53 { any; };",
        "    allow-query { any; };",
        "    recursion yes;",
        "    dnssec-enable no;",
        "    dnssec-validation no;",
        "};",
        "",
    ]

    zone_map: Dict[Path, Iterable] = {}
    zone_files: Dict[Path, str] = {}

    for zone in service.dns_zones.all():
        zone_path = Path(zone.zone_file)
        if not zone_path.is_absolute():
            zone_path = settings.DNS_CONFIG_ROOT / zone_path
        config_lines.append("zone \"%s\" IN {" % zone.name)
        config_lines.append("    type master;")
        config_lines.append(f"    file \"{zone_path}\";")
        if zone.allow_updates:
            config_lines.append("    allow-update { any; };")
        else:
            config_lines.append("    allow-update { none; };")
        config_lines.append("};")
        config_lines.append("")
        zone_map[zone_path] = zone.records.all()

    for zone_path, records in zone_map.items():
        record_groups = defaultdict(list)
        for record in records:
            record_groups[record.name].append(record)
        zone_lines = ["$TTL 3600", "@ IN SOA ns1. hostmaster. (", "        2024010101 ; serial", "        3600       ; refresh", "        900        ; retry", "        604800     ; expire", "        86400 )    ; minimum", "", "    IN NS ns1.", ""]
        for name, recs in record_groups.items():
            for record in recs:
                value = record.value
                if record.priority is not None:
                    value = f"{record.priority} {value}"
                zone_lines.append(f"{name} {record.ttl} IN {record.record_type.upper()} {value}")
        zone_files[zone_path] = "\n".join(zone_lines).strip() + "\n"

    return "\n".join(config_lines).strip() + "\n", zone_files


def apply_service_configuration(service: ServiceConfig) -> None:
    """Render and write configuration for the provided service."""

    if service.service_type == ServiceConfig.ServiceType.DHCP:
        target = Path(service.config_path or settings.DHCP_CONFIG_PATH)
        ensure_parent(target)
        content = render_dhcp_config(service)
        target.write_text(content, encoding="utf-8")
    elif service.service_type == ServiceConfig.ServiceType.DNS:
        main_config = Path(service.config_path or (settings.DNS_CONFIG_ROOT / "named.conf"))
        ensure_parent(main_config)
        config_content, zone_files = render_dns_config(service)
        main_config.write_text(config_content, encoding="utf-8")
        for zone_path, zone_content in zone_files.items():
            zone_path = Path(zone_path)
            ensure_parent(zone_path)
            zone_path.write_text(zone_content, encoding="utf-8")
    elif service.service_type == ServiceConfig.ServiceType.TFTP:
        target_root = Path(service.config_path or settings.TFTP_ROOT)
        target_root.mkdir(parents=True, exist_ok=True)
        # TFTP artifacts are managed individually by automation. Nothing to render yet.
    elif service.service_type == ServiceConfig.ServiceType.KICKSTART:
        target_root = Path(service.config_path or settings.KICKSTART_ROOT)
        target_root.mkdir(parents=True, exist_ok=True)
        # Kickstart profiles map to files stored under the target root.
    else:  # pragma: no cover - defensive fallback
        raise ValueError(f"Unsupported service type: {service.service_type}")

    service.last_applied = timezone.now()
    service.save(update_fields=["last_applied"])
