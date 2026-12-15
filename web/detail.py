"""Shared data fetching (filters + pagination) for the detail pages."""

import math
import re
from datetime import datetime, timedelta

from database.models import (
    DnsRecord,
    Http,
    LiveSubdomains,
    Ports,
    Subdomains,
)


TABS = ["subdomains", "lives", "http", "ports", "dns"]
ROW_LIMIT = 500  # hard cap for the "All" page size
PER_PAGE_CHOICES = [50, 100, 200, 400]  # 0 means "all"
DEFAULT_PER_PAGE = 100

STATUS_FILTERS = ["all", "200", "2xx", "3xx", "4xx", "5xx"]

MODELS = {
    "subdomains": Subdomains,
    "lives": LiveSubdomains,
    "http": Http,
    "ports": Ports,
    "dns": DnsRecord,
}


def _cdn_subdomains(program_name):
    return [
        live.subdomain
        for live in LiveSubdomains.objects(program_name=program_name, tag="cdn")
    ]


def build_query(
    program_name,
    tab,
    q="",
    status="all",
    tech="",
    title="",
    cdn=False,
    fresh=False,
):
    """Build the MongoEngine query for a tab, applying display-only filters."""
    model = MODELS.get(tab)
    if not model:
        return None

    query = model.objects(program_name=program_name)

    if q:
        query = query.filter(subdomain__icontains=q)

    if tab != "http":
        return query

    if status in ("2xx", "3xx", "4xx", "5xx"):
        query = query.filter(status_code__regex="^" + status[0])
    elif status.isdigit() and len(status) == 3:
        query = query.filter(status_code=status)

    if tech:
        query = query.filter(
            __raw__={"tech": {"$regex": re.escape(tech), "$options": "i"}}
        )

    if title:
        query = query.filter(title__icontains=title)

    if cdn:
        query = query.filter(subdomain__in=_cdn_subdomains(program_name))

    if fresh:
        query = query.filter(
            created_date__gte=datetime.now() - timedelta(hours=24)
        )

    return query


def paginate(query, page=1, per_page=DEFAULT_PER_PAGE):
    """Return (rows, total, page, per_page, total_pages). per_page=0 means all."""
    total = query.count()

    if per_page not in PER_PAGE_CHOICES:
        per_page = 0

    if per_page:
        total_pages = max(1, int(math.ceil(float(total) / per_page)))
        page = max(1, min(page, total_pages))
        rows = list(
            query.order_by("-last_update").skip((page - 1) * per_page).limit(per_page)
        )
    else:
        total_pages = 1
        page = 1
        rows = list(query.order_by("-last_update").limit(ROW_LIMIT))

    return rows, total, page, per_page, total_pages


def fetch_rows(program_name, tab, q="", limit=ROW_LIMIT):
    """Backwards-compatible helper: rows for a tab without pagination."""
    query = build_query(program_name, tab, q=q)
    if query is None:
        return "subdomains", []

    return tab, list(query.order_by("-last_update")[:limit])
