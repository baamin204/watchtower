from database.models import Programs, Ports
from utils import current_time, send_discord_message
from datetime import datetime


def upsert_port(scope, subdomain, ip, port, protocol="tcp", service=""):
    """
    Store (or refresh) an open port discovered for a subdomain.
    Sends a Discord alert only the first time a port is seen.
    """
    program = Programs.objects(scopes=scope).first()

    if not program:
        print(f"[{current_time()}] scope for '{scope}' does not exist in watchtower")
        return False

    port = int(port)
    protocol = protocol or "tcp"

    existing = Ports.objects(
        program_name=program.program_name,
        subdomain=subdomain,
        ip=ip,
        port=port,
        protocol=protocol,
    ).first()

    if existing:
        if service and existing.service != service:
            existing.service = service
        existing.last_update = datetime.now()
        existing.save()
    else:
        # Alert once per (ip, port), even when many subdomains share the same IP.
        known_on_program = Ports.objects(
            program_name=program.program_name,
            ip=ip,
            port=port,
            protocol=protocol,
        ).first()

        new_port = Ports(
            program_name=program.program_name,
            subdomain=subdomain,
            scope=scope,
            ip=ip,
            port=port,
            protocol=protocol,
            service=service or "",
            created_date=datetime.now(),
            last_update=datetime.now(),
        )
        new_port.save()

        if not known_on_program:
            send_discord_message(
                f"```'{subdomain}' new open port {ip}:{port}/{protocol} "
                f"has been added to '{program.program_name}' program```"
            )

        print(f"[{current_time()}] Inserted new open port: {subdomain} -> {ip}:{port}/{protocol}")

    return True
