#!/usr/bin/env python3
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.selectors import get_all_programs

from config import config
from utils import current_time, run_command_in_zsh


if __name__ == "__main__":
    programs = get_all_programs()

    for program in programs:
        for domain in program.scopes:
            print(f"[{current_time()}] running full DNS records for '{domain}' domain...")

            dns_path = config().get("WATCH_DIR") + "dns"
            run_command_in_zsh(f"{sys.executable} {dns_path}/watch_dns_full.py {domain}")
