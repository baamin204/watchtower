from database.models import Subdomains
from datetime import datetime, timedelta


def get_fresh_subdomains():
    twenty_four_hours_ago = datetime.now() - timedelta(hours=24)
    return Subdomains.objects(created_date__gte=twenty_four_hours_ago)


def get_subdomains_of_domain(domain):
    return Subdomains.objects(scope=domain)

def get_subdomains_of_program(p_name):
    return Subdomains.objects(program_name=p_name)

def get_all_subdomains():
    return Subdomains.objects().all()

def get_single_subdomain(subdomain):
    return Subdomains.objects(subdomain=subdomain).first()