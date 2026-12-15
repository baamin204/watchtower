from utils import run_command_in_zsh


class Colors:
    GRAY = "\033[90m"
    RESET = "\033[0m"


def httpx(subdomain):

    command = f"echo {subdomain} | httpx -silent -json -favicon -fhr -tech-detect -irh -include-chain -timeout 3 -retries 1 -threads 5 -rate-limit 4 -ports 443 -extract-fqdn -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:108.0) Gecko/20100101 Firefox/108.0' -H 'Referer: https://{subdomain}'"

    print(f"{Colors.GRAY}Executing commands: {command}{Colors.RESET}")

    result = run_command_in_zsh(command, read_line=False)
    return result
