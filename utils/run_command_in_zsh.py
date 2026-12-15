# utils/shell_utils.py
import subprocess

from .paths import tool_env


def run_command_in_zsh(command, read_line=True):
    try:
        result = subprocess.run(
            ["zsh", "-c", command],
            capture_output=True,
            text=True,
            env=tool_env(),
        )
        if result.returncode != 0:
            # zsh reports "command not found" as 127; keep the message visible.
            print("Error occurred:", result.stderr)
            return False
        if read_line:
            return result.stdout.splitlines()
        return result.stdout
    except subprocess.CalledProcessError as exc:
        print("Status : FAIL", exc.returncode, exc.output)


def run_command_capture(command, timeout=None, pipefail=False):
    """Run a command and return the full CompletedProcess (stdout + stderr).

    Useful for tools that need to inspect HTTP/network errors instead of
    silently reporting "0 results". With pipefail=True, a failure anywhere in
    a shell pipeline makes the return code non-zero.
    """
    args = ["zsh", "-c", command]
    if pipefail:
        args = ["zsh", "-o", "pipefail", "-c", command]

    try:
        return subprocess.run(
            args,
            capture_output=True,
            text=True,
            env=tool_env(),
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode(errors="replace")
        if isinstance(stderr, bytes):
            stderr = stderr.decode(errors="replace")
        note = f"command timed out after {timeout}s"
        stderr = (stderr + "\n" + note).strip()
        return subprocess.CompletedProcess(args, 124, stdout, stderr)
