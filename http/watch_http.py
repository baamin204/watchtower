#!/usr/bin/env python3
import sys, os, json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.selectors import get_lives_by_domain
from database.services import upsert_http
from utils import current_time
from tools import httpx


if __name__ == "__main__":
    domain = sys.argv[1] if len(sys.argv) > 1 else False

    if domain is False:
        print(f"Usage: watch_http domain")
        sys.exit()

    # CDN-fronted hosts still serve the app (Cloudflare, Fastly…), so probe
    # them too. Only the port scan stays limited to non-CDN IPs.
    obj_lives = list(get_lives_by_domain(domain=domain, tag="public")) + list(
        get_lives_by_domain(domain=domain, tag="cdn")
    )

    if obj_lives:
        print(f"[{current_time()}] running HTTPx module for '{domain}'")

        probed = 0
        for obj_live in obj_lives:
            subdomain = obj_live.subdomain
            result = httpx(subdomain)
            if not result or not isinstance(result, str):
                print(f"[{current_time()}] httpx failed or returned no output for {subdomain}")
                continue
            try:
                json_obj = json.loads(result)
            except ValueError as exc:
                print(f"[{current_time()}] httpx returned invalid JSON for {subdomain}: {exc}")
                continue
            http = {
                "subdomain": subdomain,
                "scope": domain,
                "ips": json_obj.get("a", ""),
                "tech": json_obj.get("tech", []),
                "title": json_obj.get("title", ""),
                "status_code": str(json_obj.get("status_code", "")),
                "headers": json_obj.get("header", {}),
                "url": json_obj.get("url", ""),
                "final_url": json_obj.get("final_url", ""),
                "favicon": json_obj.get("favicon", ""),
            }
            upsert_http(**http)
            probed += 1
        print(f"[{current_time()}] HTTP probe finished for '{domain}': {probed}/{len(obj_lives)} live host(s)")
