from mongoengine import Document, StringField, IntField, DateTimeField
from datetime import datetime


class Runs(Document):
    program_name = StringField()
    scope = StringField()
    stage = StringField(required=True)
    command = StringField()
    status = StringField(default="queued")  # queued | running | success | failed | stopped
    exit_code = IntField()
    log_path = StringField()
    created_date = DateTimeField(default=datetime.now)
    started_at = DateTimeField()
    finished_at = DateTimeField()

    meta = {
        "indexes": [
            {"fields": ["-created_date"]},
            {"fields": ["program_name", "-created_date"]},
            {"fields": ["status"]},
        ]
    }
