from database.models import Subdomains, LiveSubdomains

from datetime import datetime, timedelta


def get_all_lives():
    # twelve_hours_ago = datetime.now() - timedelta(hours=12)
    # return LiveSubdomains.objects(last_update__gte=twelve_hours_ago).all()
    return LiveSubdomains.objects().all()


def get_all_lives_fresh():
    twenty_four_hours_ago = datetime.now() - timedelta(hours=24)
    return LiveSubdomains.objects(created_date__gte=twenty_four_hours_ago)


def get_lives_by_domain(domain, tag=None):
    if tag:
        return LiveSubdomains.objects(scope=domain, tag=tag)
    return LiveSubdomains.objects(scope=domain)


def get_lives_by_provider(provider):
    twelve_hours_ago = datetime.now() - timedelta(hours=12)
    subdomains = Subdomains.objects(providers=[provider])
    sub_urls = [sub.subdomain for sub in subdomains]
    lives = LiveSubdomains.objects(
        subdomain__in=sub_urls, last_update__gte=twelve_hours_ago
    )
    return lives


def get_good_lives():
    twelve_hours_ago = datetime.now() - timedelta(hours=12)
    subdomains = Subdomains.objects(providers__size=1)
    sub_urls = [sub.subdomain for sub in subdomains]
    lives = LiveSubdomains.objects(
        subdomain__in=sub_urls, last_update__gte=twelve_hours_ago
    )
    return lives


def get_single_live(subdomain):
    return LiveSubdomains.objects(subdomain=subdomain).first()