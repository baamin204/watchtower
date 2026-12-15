from database.models import DnsRecord
from datetime import datetime, timedelta


def get_all_dns_records():
    return DnsRecord.objects().all()


def get_dns_records_by_domain(domain):
    return DnsRecord.objects(scope=domain)


def get_dns_records_by_program(program_name):
    return DnsRecord.objects(program_name=program_name)


def get_dns_records_by_subdomain(subdomain):
    return DnsRecord.objects(subdomain=subdomain)


def get_fresh_dns_records():
    twenty_four_hours_ago = datetime.now() - timedelta(hours=24)
    return DnsRecord.objects(created_date__gte=twenty_four_hours_ago)
