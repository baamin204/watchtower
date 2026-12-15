from mongoengine import Document, StringField, IntField, DateTimeField
from datetime import datetime


class Ports(Document):
    program_name = StringField(required=True)
    subdomain = StringField(required=True)
    scope = StringField(required=True)
    ip = StringField(required=True)
    port = IntField(required=True)
    protocol = StringField(default="tcp")
    service = StringField()
    created_date = DateTimeField(default=datetime.now)
    last_update = DateTimeField(default=datetime.now)

    meta = {
        "indexes": [
            {"fields": ["program_name", "subdomain", "ip", "port", "protocol"], "unique": True},
            {"fields": ["program_name", "port"]},
            {"fields": ["scope"]},
        ]
    }
