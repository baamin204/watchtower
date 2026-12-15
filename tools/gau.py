import re

from config import config
from utils import run_command_capture


class Colors:
    GRAY = "\033[90m"
    RESET = "\033[0m"


ALLOWED_PROVIDERS = ("wayback", "commoncrawl", "otx", "urlscan")


def _settings():
    cfg = config()
    raw = cfg.get("GAU_PROVIDERS") or "wayback,urlscan"
    providers = [
        part.strip().lower()
        for part in str(raw).split(",")
        if part.strip().lower() in ALLOWED_PROVIDERS
    ]
    if not providers:
        providers = ["wayback", "urlscan"]

    try:
        timeout = int(cfg.get("GAU_TIMEOUT") or 12)
    except (TypeError, ValueError):
        timeout = 12
    timeout = max(1, min(timeout, 120))
    return providers, timeout


def _warning_texts(stderr):
    warnings = []
    for line in (stderr or "").splitlines():
        if "level=warning" not in line.lower():
            continue
        if "config file" in line.lower():
            continue
        match = re.search(r'msg="([^"]+)"', line)
        message = match.group(1) if match else line.strip()
        provider = re.search(r"provider=(\S+)", line)
        if provider:
            message = f"{provider.group(1)}: {message}"
        if message not in warnings:
            warnings.append(message)
    return warnings


def gau(domain):
    providers, timeout = _settings()
    provider_arg = ",".join(providers)
    command = (
        f"gau {domain} --threads 10 --subs --providers {provider_arg} "
        f"--timeout {timeout} --verbose | unfurl domain | sort -u"
    )
    print(f"{Colors.GRAY}Executing commands: {command}{Colors.RESET}")

    proc = run_command_capture(command, timeout=timeout * 4 + 30, pipefail=True)
    stdout = proc.stdout or ""
    stderr = proc.stderr or ""
    res = [line for line in stdout.splitlines() if line.strip()]

    if proc.returncode != 0:
        reason = stderr.strip().splitlines()[-1] if stderr.strip() else f"exit {proc.returncode}"
        if "timed out" in reason or proc.returncode == 124:
            print(f"[gau] command timed out (providers={provider_arg}, timeout={timeout}s)")
        else:
            print(f"[gau] command failed ({proc.returncode}): {reason[:240]}")

    if not res:
        warnings = _warning_texts(stderr)
        for warning in warnings[:5]:
            print(f"[gau] warning: {warning}")
        if not warnings and proc.returncode == 0:
            print(f"[gau] no URLs returned (providers={provider_arg}, timeout={timeout}s)")

    res_num = len(res)
    print(
        f"{Colors.GRAY}done for {domain}, results: {res_num} "
        f"(providers={provider_arg}, timeout={timeout}s){Colors.RESET}"
    )
    return res
