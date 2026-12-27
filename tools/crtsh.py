import time

import psycopg2
import requests


class Colors:
    GRAY = "\033[90m"
    RESET = "\033[0m"


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


def _extract_names(domain, raw_values):
    """Keep only in-scope, non-wildcard subdomains of `domain` (deduplicated)."""
    domain = domain.lower().strip().rstrip(".")
    suffix = "." + domain
    names = set()
    for value in raw_values:
        for line in str(value or "").splitlines():
            name = line.strip().lower().rstrip(".")
            if not name or "*" in name:
                continue
            if name.endswith(suffix):
                names.add(name)
    return sorted(names)


def _crtsh_postgres(domain):
    # Database connection parameters
    db_params = {
        "dbname": "certwatch",
        "user": "guest",
        "password": "",  # Add password if required
        "host": "crt.sh",
        "port": 5432,
        "connect_timeout": 15,
    }

    # SQL query
    query = """
    SELECT
        ci.NAME_VALUE
    FROM
        certificate_and_identities ci
    WHERE
        plainto_tsquery('certwatch', %s) @@ identities(ci.CERTIFICATE)
    """

    connection = psycopg2.connect(**db_params)
    try:
        connection.autocommit = True
        cursor = connection.cursor()
        cursor.execute(query, ("%." + domain,))
        rows = cursor.fetchall()
        return _extract_names(domain, [row[0] for row in rows])
    finally:
        try:
            connection.close()
        except Exception:
            pass


def _crtsh_http(domain):
    """Fallback to the public crt.sh JSON endpoint when Postgres rejects us."""
    url = "https://crt.sh/"
    response = requests.get(
        url,
        params={"q": f"%.{domain}", "output": "json"},
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        timeout=35,
    )
    if response.status_code != 200:
        raise RuntimeError(f"crt.sh HTTP {response.status_code}")

    data = response.json()
    values = []
    if isinstance(data, list):
        for row in data:
            if not isinstance(row, dict):
                continue
            for key in ("name_value", "common_name"):
                if row.get(key):
                    values.append(row[key])
    return _extract_names(domain, values)


def crtsh(domain):
    last_error = None

    # crt.sh's Postgres server sometimes hits max_client_conn; retry briefly.
    for attempt in range(1, 3):
        try:
            results = _crtsh_postgres(domain)
            print(f"[crtsh] postgres ok for {domain}: {len(results)} subdomains")
            return results
        except Exception as exc:
            last_error = exc
            message = str(exc).strip().splitlines()[0] if str(exc).strip() else ""
            print(
                f"[crtsh] postgres attempt {attempt} failed: "
                f"{type(exc).__name__}: {message[:160]}"
            )
            if attempt < 2:
                time.sleep(1)

    print(
        f"[crtsh] postgres unavailable ({type(last_error).__name__}); "
        "trying crt.sh HTTP API..."
    )
    try:
        results = _crtsh_http(domain)
        print(f"[crtsh] HTTP API ok for {domain}: {len(results)} subdomains")
        return results
    except Exception as exc:
        print(
            f"[crtsh] HTTP API failed: {type(exc).__name__}: {str(exc)[:160]}"
        )
        return []
