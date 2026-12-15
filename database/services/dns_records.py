from database.models import Programs, DnsRecord
from utils import current_time
from datetime import datetime

VALID_RECORD_TYPES = ("A", "AAAA", "CNAME", "MX", "TXT", "NS", "SOA", "AXFR")


def upsert_dns_record(scope, subdomain, record_type, value, source="dnsx"):
    """
    Store (or refresh) a single DNS record.

    record_type: A | AAAA | CNAME | MX | TXT | NS | SOA | AXFR
    source:      dnsx | axfr
    """
    program = Programs.objects(scopes=scope).first()

    if not program:
        print(f"[{current_time()}] scope for '{scope}' does not exist in watchtower")
        return False

    record_type = str(record_type).upper().strip()
    value = str(value).strip()

    if not record_type or not value:
        return False

    existing = DnsRecord.objects(
        program_name=program.program_name,
        subdomain=subdomain,
        record_type=record_type,
        value=value,
    ).first()

    if existing:
        existing.source = source
        existing.last_update = datetime.now()
        existing.save()
    else:
        new_record = DnsRecord(
            program_name=program.program_name,
            subdomain=subdomain,
            scope=scope,
            record_type=record_type,
            value=value,
            source=source,
            created_date=datetime.now(),
            last_update=datetime.now(),
        )
        new_record.save()
        print(f"[{current_time()}] Inserted DNS record: {subdomain} {record_type} {value[:80]}")

    return True
