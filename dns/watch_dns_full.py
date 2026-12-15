#!/usr/bin/env python3
import sys
import json
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.selectors import get_program_by_scope, get_subdomains_of_domain
from database.services import upsert_dns_record, upsert_subdomain

from tools import dns_records, zone_transfer

from utils import current_time, is_in_scope


RECORD_FIELDS = {
    "a": "A",
    "aaaa": "AAAA",
    "cname": "CNAME",
    "mx": "MX",
    "txt": "TXT",
    "ns": "NS",
    "soa": "SOA",
}


def parse_axfr_line(line):
    """Turn 'name. 3600 IN A 1.2.3.4' into ('name', 'A', '1.2.3.4')."""
    parts = line.split(None, 4)
    if len(parts) < 5:
        return None

    name = parts[0].rstrip(".").lower()
    record_type = parts[3].upper()
    value = parts[4].strip()

    if not name or not record_type or not value:
        return None

    return name, record_type, value


if __name__ == "__main__":
    domain = sys.argv[1] if len(sys.argv) > 1 else False

    if not domain:
        print("Usage: watch_dns_full <domain>")
        sys.exit()

    program = get_program_by_scope(domain)

    if not program:
        print(f"[{current_time()}] scope for '{domain}' does not exist in watchtower")
        sys.exit()

    obj_subdomains = get_subdomains_of_domain(domain)
    hosts = [obj.subdomain for obj in obj_subdomains] + [domain]

    print(f"[{current_time()}] running full DNS records module for '{domain}' ({len(hosts)} hosts)")

    results = dns_records(hosts)
    stored = 0

    for result in results:
        try:
            obj = json.loads(result)
        except (ValueError, TypeError):
            continue

        host = obj.get("host")

        if not host:
            continue

        for field, record_type in RECORD_FIELDS.items():
            values = obj.get(field) or []

            for value in values:
                if isinstance(value, dict):
                    # SOA is returned as a structured object by dnsx
                    value = " ".join(
                        str(value.get(key, ""))
                        for key in ("name", "ns", "mailbox", "serial", "refresh", "retry", "expire", "minttl")
                    )

                if upsert_dns_record(domain, host, record_type, value, source="dnsx"):
                    stored += 1

    print(f"[{current_time()}] stored {stored} DNS records for '{domain}'")

    # ------------------------------------------------------------------
    # Zone transfer (AXFR) - zero cost, jackpot when the DNS is misconfigured
    # ------------------------------------------------------------------
    print(f"[{current_time()}] checking zone transfer (AXFR) for '{domain}'")

    axfr_lines = zone_transfer(domain)
    axfr_stored = 0

    for line in axfr_lines:
        parsed = parse_axfr_line(line)

        if not parsed:
            continue

        name, record_type, value = parsed

        if not is_in_scope(name, program.scopes, program.ooscopes):
            continue

        if upsert_dns_record(domain, name, record_type, value, source="axfr"):
            axfr_stored += 1

        # A successful zone transfer may reveal hostnames never seen by any
        # passive source, so feed them back into the subdomain pipeline.
        upsert_subdomain(program.program_name, name, "axfr")

    if axfr_stored:
        print(f"[{current_time()}] AXFR succeeded for '{domain}', stored {axfr_stored} records")
    else:
        print(f"[{current_time()}] AXFR refused or empty for '{domain}'")
