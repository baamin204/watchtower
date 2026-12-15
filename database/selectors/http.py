from database.models import Http, Subdomains
from datetime import datetime, timedelta


def get_all_http_services():
    return Http.objects().all()


def get_latest_http_services():
    twelve_hours_ago = datetime.now() - timedelta(hours=12)
    return Http.objects(last_update__gte=twelve_hours_ago)


def get_http_services_by_domain(domain):
    return Http.objects(scope=domain)


def get_fresh_http_services():
    twenty_four_hours_ago = datetime.now() - timedelta(hours=24)
    return Http.objects(created_date__gte=twenty_four_hours_ago)


def get_http_services_by_provider(provider):
    twelve_hours_ago = datetime.now() - timedelta(hours=12)
    subdomains = Subdomains.objects(providers=[provider])
    sub_urls = [sub.subdomain for sub in subdomains]
    https = Http.objects(subdomain__in=sub_urls, last_update__gte=twelve_hours_ago)
    return https
