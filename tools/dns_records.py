import os
import tempfile

from utils import run_command_in_zsh


class Colors:
    GRAY = "\033[90m"
    RESET = "\033[0m"


def dns_records(hosts):
    """
    Resolve full DNS record set (A, AAAA, CNAME, MX, TXT, NS, SOA) with dnsx.

    Returns a list of raw JSON lines. Example:
      {"host":"www.example.com","a":["1.2.3.4"],"cname":["example.com"],...}
    """
    if not hosts:
        return []

    with tempfile.NamedTemporaryFile(delete=False, mode="w") as temp_file:
        for host in hosts:
            temp_file.write(f"{host}\n")
        hosts_file = temp_file.name

    command = (
        f"dnsx -l {hosts_file} -silent "
        f"-a -aaaa -cname -mx -txt -ns -soa -resp -json "
        f"-rl 30 -t 10 -r 8.8.4.4,129.250.35.251,208.67.222.222"
    )

    print(f"{Colors.GRAY}Executing command: {command}{Colors.RESET}")

    results = run_command_in_zsh(command)
    os.remove(hosts_file)

    if not results:
        return []

    return results


def zone_transfer(domain):
    """
    Best-effort AXFR check against every authoritative nameserver of `domain`.
    Returns the raw successful transfer lines (empty list when refused).
    """
    nameservers = run_command_in_zsh(f"dig +short NS {domain}") or []

    lines = []
    for nameserver in nameservers:
        nameserver = nameserver.strip().rstrip(".")
        if not nameserver:
            continue

        command = f"dig +time=5 +tries=1 +short AXFR @{nameserver} {domain}"
        print(f"{Colors.GRAY}Executing command: {command}{Colors.RESET}")

        result = run_command_in_zsh(command) or []
        for line in result:
            line = line.strip()
            if not line:
                continue
            if line.startswith(";"):
                # "; Transfer failed." / "; Communication error ..."
                continue
            lines.append(line)

    return lines
