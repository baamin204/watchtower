from mongoengine import Document, StringField, DateTimeField
from datetime import datetime


class DnsRecord(Document):
    program_name = StringField(required=True)
    subdomain = StringField(required=True)
    scope = StringField(required=True)
    record_type = StringField(required=True)
    value = StringField(required=True)
    source = StringField(default="dnsx")
    created_date = DateTimeField(default=datetime.now)
    last_update = DateTimeField(default=datetime.now)

    # NOTE: 'value' is intentionally not part of a unique index because TXT
    # records can exceed MongoDB's index key limit. Deduplication happens in
    # upsert_dns_record().
    meta = {
        "indexes": [
            {"fields": ["program_name", "subdomain", "record_type"]},
            {"fields": ["scope"]},
        ]
    }
