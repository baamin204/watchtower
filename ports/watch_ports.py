#!/usr/bin/env python3
import sys
import json
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.selectors import get_lives_by_domain
from database.services import upsert_port

from tools import naabu

from utils import current_time


if __name__ == "__main__":
    domain = sys.argv[1] if len(sys.argv) > 1 else False

    if not domain:
        print("Usage: watch_ports <domain>")
        sys.exit()

    # Only scan public IPs: CDN / private ranges belong to providers and are
    # both noisy and out of the program's attack surface.
    obj_lives = get_lives_by_domain(domain=domain, tag="public")

    if not obj_lives:
        print(f"[{current_time()}] no public live subdomains for '{domain}'")
        sys.exit()

    ip_to_subdomains = {}
    for obj_live in obj_lives:
        for ip in obj_live.ips or []:
            ip_to_subdomains.setdefault(ip, set()).add(obj_live.subdomain)

    ips = sorted(ip_to_subdomains.keys())

    print(f"[{current_time()}] running ports scan for '{domain}' ({len(ips)} unique IPs)")

    results = naabu(ips)
    inserted = 0

    for result in results:
        try:
            obj = json.loads(result)
        except (ValueError, TypeError):
            continue

        ip = obj.get("ip") or obj.get("host")
        port = obj.get("port")

        if not ip or port is None:
            continue

        for subdomain in ip_to_subdomains.get(ip, []):
            if upsert_port(
                scope=domain,
                subdomain=subdomain,
                ip=ip,
                port=port,
                protocol=obj.get("protocol", "tcp"),
            ):
                inserted += 1

    print(f"[{current_time()}] ports scan done for '{domain}', stored {inserted} port records")
