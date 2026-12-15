from mongoengine import Document, StringField, DateTimeField, DictField, ListField
from datetime import datetime

class Programs(Document):
    program_name = StringField(required=True)
    created_date = DateTimeField(default=datetime.now)
    config = DictField()
    scopes = ListField(StringField(), default=[])
    ooscopes = ListField(StringField(), default=[])

    meta = {
        'indexes': [
            {'fields': ['program_name'], 'unique': True}
        ]
    }
