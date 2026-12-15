from database.models import Ports
from datetime import datetime, timedelta


def get_all_ports():
    return Ports.objects().all()


def get_ports_by_domain(domain):
    return Ports.objects(scope=domain)


def get_ports_by_program(program_name):
    return Ports.objects(program_name=program_name)


def get_ports_by_subdomain(subdomain):
    return Ports.objects(subdomain=subdomain)


def get_fresh_ports():
    twenty_four_hours_ago = datetime.now() - timedelta(hours=24)
    return Ports.objects(created_date__gte=twenty_four_hours_ago)
