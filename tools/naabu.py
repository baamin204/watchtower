import os
import tempfile

from utils import run_command_in_zsh


class Colors:
    GRAY = "\033[90m"
    RESET = "\033[0m"


def naabu(targets, top_ports=1000, rate=1000):
    """
    Fast port scan (ProjectDiscovery naabu).

    targets: list of IPs or hostnames
    Returns a list of raw JSON lines:
      {"host":"1.2.3.4","ip":"1.2.3.4","port":443,"protocol":"tcp",...}
    """
    if not targets:
        return []

    with tempfile.NamedTemporaryFile(delete=False, mode="w") as temp_file:
        for target in targets:
            temp_file.write(f"{target}\n")
        targets_file = temp_file.name

    command = (
        f"naabu -list {targets_file} -silent -json "
        f"-top-ports {top_ports} -rate {rate} -retries 1 -timeout 1000"
    )

    print(f"{Colors.GRAY}Executing command: {command}{Colors.RESET}")

    results = run_command_in_zsh(command)
    os.remove(targets_file)

    if not results:
        return []

    return results
