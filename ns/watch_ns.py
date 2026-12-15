#!/usr/bin/env python3
import sys
import json
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.services import upsert_lives
from database.selectors import get_subdomains_of_domain

from tools import dnsx

from utils import current_time, get_ip_tag


if __name__ == "__main__":
    # Get the domain from command-line arguments
    domain = sys.argv[1] if len(sys.argv) > 1 else False

    if not domain:
        print("Usage: watch_ns <domain>")
        sys.exit()

    # Retrieve subdomains associated with the given domain from the database
    obj_subs = get_subdomains_of_domain(domain)

    # Always resolve the apex too: for single-site / ad-hoc recon the main
    # domain is the most important host and may have no subdomains at all.
    hosts = sorted({obj_sub.subdomain for obj_sub in obj_subs} | {domain})

    print(f"[{current_time()}] Running Dnsx module for '{domain}' ({len(hosts)} hosts)")

    # Call the dnsx function with the list of subdomains and domain name
    results = dnsx(hosts, domain) or []
    live = 0

    for result in results:
        try:
            obj = json.loads(result)
        except (ValueError, TypeError):
            continue

        host = obj.get("host")
        ips = obj.get("a") or []

        # dnsx -resp -json also emits NXDOMAIN/no-answer rows; only live hosts
        # belong in the LiveSubdomains collection (HTTP/ports read from there).
        if not host or not ips:
            continue

        tag = get_ip_tag(list(ips))
        upsert_lives(
            domain=domain,
            subdomain=host,
            ips=list(ips),
            tag=tag,
        )
        live += 1

    print(
        f"[{current_time()}] Dnsx resolved {live} live host(s) "
        f"out of {len(hosts)} host(s) for '{domain}'"
    )
