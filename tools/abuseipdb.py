import re

import requests

from config import config


class Colors:
    GRAY = "\033[90m"
    RESET = "\033[0m"


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


def _cookie_header():
    """Build a Cookie header from config/.env values (no hardcoded session)."""
    cfg = config()
    cookie = (cfg.get("ABUSEIPDB_COOKIE") or "").strip()
    if cookie:
        # Accept either a full Cookie header or a bare cookie value.
        return cookie if "=" in cookie else "abuseipdb_session=" + cookie

    session = (cfg.get("ABUSEIPDB_SESSION") or "").strip()
    if session and session.upper() != "YOUR-SESSION":
        return "abuseipdb_session=" + session
    return ""


def abuseipdb(domain):
    cookie = _cookie_header()
    if not cookie:
        print(
            f"{Colors.GRAY}[abuseipdb] skipped: ABUSEIPDB_SESSION / ABUSEIPDB_COOKIE "
            f"is not set in config/.env (the old placeholder cookie is not used). "
            f"Add a logged-in browser cookie to enable this source.{Colors.RESET}"
        )
        return []

    url = f"https://www.abuseipdb.com/whois/{domain}"
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Cookie": cookie,
    }

    print(f"{Colors.GRAY}Fetching {url} with AbuseIPDB session cookie{Colors.RESET}")
    try:
        response = requests.get(url, headers=headers, timeout=20)
    except requests.RequestException as exc:
        print(f"[abuseipdb] request failed: {type(exc).__name__}: {str(exc)[:160]}")
        return []

    if response.status_code != 200:
        if response.status_code == 403 and (
            response.headers.get("cf-mitigated")
            or "just a moment" in response.text.lower()
        ):
            print(
                "[abuseipdb] blocked by Cloudflare challenge (HTTP 403); "
                "a browser cf_clearance cookie or an official API key is required"
            )
        else:
            print(
                f"[abuseipdb] HTTP {response.status_code} from abuseipdb.com; no results"
            )
        return []

    results = []
    seen = set()
    for raw in re.findall(r"<li>\s*([^<]+?)\s*</li>", response.text):
        name = raw.strip()
        if not name or not re.match(r"^\w", name):
            continue
        fqdn = f"{name}.{domain}"
        if fqdn not in seen:
            seen.add(fqdn)
            results.append(fqdn)

    print(f"{Colors.GRAY}done for {domain}, results: {len(results)}{Colors.RESET}")
    return results
