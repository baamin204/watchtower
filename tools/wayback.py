import requests

from utils import run_command_in_zsh


class Colors:
    GRAY = "\033[90m"
    RESET = "\033[0m"


def _diagnose_empty(domain):
    """Explain why waybackurls returned nothing (waybackurls ignores HTTP errors)."""
    url = "https://web.archive.org/cdx/search/cdx"
    try:
        response = requests.get(
            url,
            params={"url": domain, "limit": 1, "output": "json"},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10,
        )
    except requests.RequestException as exc:
        print(
            f"[wayback] archive.org unreachable ({type(exc).__name__}: {str(exc)[:140]})"
        )
        return

    if response.status_code == 429:
        print(
            "[wayback] archive.org rate-limited this IP (HTTP 429) — "
            "change network/VPN or retry later"
        )
    elif response.status_code != 200:
        print(f"[wayback] archive.org returned HTTP {response.status_code}; 0 results")
    else:
        body = response.text.strip()
        if not body or body == "[]":
            print(f"[wayback] no archived URLs found for {domain}")
        else:
            print(
                "[wayback] archive.org has data but waybackurls returned nothing — "
                "check the waybackurls binary"
            )


def wayback(domain):
    command = f"echo {domain} | waybackurls | unfurl domain | sort -u"
    print(f"{Colors.GRAY}Executing commands: {command}{Colors.RESET}")
    res = run_command_in_zsh(command)
    if not res:
        _diagnose_empty(domain)
    res_num = len(res) if res else 0
    print(f"{Colors.GRAY}done for {domain}, results: {res_num}{Colors.RESET}")
    return res
