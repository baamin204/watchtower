import os
import re
import signal
import subprocess
import threading
import traceback
from datetime import datetime

from config import config
from utils.paths import tool_env
from database.models import Runs
from database.services import create_run, start_run as mark_started, finish_run


_lock = threading.Lock()
_active = {}  # run_id -> Popen (None while the process is still spawning)
_stop_requested = set()


def _runs_dir():
    path = os.path.join(config().get("WATCH_DIR"), "data", "runs")
    if not os.path.isdir(path):
        os.makedirs(path)
    return path


def active_run_id():
    with _lock:
        for run_id in _active:
            if run_id != "__starting__":
                return run_id
    return None


def is_busy():
    return active_run_id() is not None


def is_active(run_id):
    with _lock:
        return run_id in _active


def start_run(stage, command, program_name="", scope=""):
    """
    Create a Runs document and execute the command in a background thread.
    Returns the run id, or None when another run is already in progress.
    """
    with _lock:
        if _active:
            return None
        _active["__starting__"] = None

    try:
        log_name = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + stage + ".log"
        log_path = os.path.join(_runs_dir(), log_name)

        run = create_run(
            stage=stage,
            command=command,
            program_name=program_name,
            scope=scope,
            log_path=log_path,
        )
        mark_started(run)
        run_id = str(run.id)

        with _lock:
            _active.pop("__starting__", None)
            _active[run_id] = None
    except Exception:
        with _lock:
            _active.pop("__starting__", None)
        raise

    thread = threading.Thread(
        target=_execute, args=(run_id, command, log_path), daemon=True
    )
    thread.start()
    return run_id


def _execute(run_id, command, log_path):
    exit_code = None
    process = None

    try:
        env = tool_env()
        env["WATCH_DIR"] = config().get("WATCH_DIR")

        with open(log_path, "w") as log_file:
            log_file.write("$ " + command + "\n\n")
            log_file.flush()

            process = subprocess.Popen(
                ["/bin/zsh", "-c", command],
                cwd=config().get("WATCH_DIR"),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1,
                env=env,
                start_new_session=True,
            )

            with _lock:
                _active[run_id] = process

            for line in process.stdout:
                log_file.write(line)
                log_file.flush()

            exit_code = process.wait()
    except Exception:
        exit_code = -1
        try:
            with open(log_path, "a") as log_file:
                log_file.write("\n[runner error]\n" + traceback.format_exc())
        except Exception:
            pass

    with _lock:
        stopped = run_id in _stop_requested
        _active.pop(run_id, None)
        _stop_requested.discard(run_id)

    if stopped:
        status = "stopped"
    elif exit_code == 0:
        status = "success"
    else:
        status = "failed"

    run = Runs.objects(id=run_id).first()
    if run:
        finish_run(run, status=status, exit_code=exit_code)


def stop_run(run_id):
    with _lock:
        process = _active.get(run_id)

    if not process:
        return False

    _stop_requested.add(run_id)

    try:
        # Kill the whole process group so child processes (python3, naabu…)
        # stop too, not just the wrapping zsh.
        os.killpg(os.getpgid(process.pid), signal.SIGTERM)
    except Exception:
        try:
            process.terminate()
        except Exception:
            pass

    try:
        process.wait(timeout=10)
    except Exception:
        try:
            os.killpg(os.getpgid(process.pid), signal.SIGKILL)
        except Exception:
            try:
                process.kill()
            except Exception:
                pass

    return True


ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def read_log(log_path, max_lines=500):
    if not log_path or not os.path.isfile(log_path):
        return ""

    try:
        with open(log_path, "r", errors="replace") as log_file:
            lines = log_file.readlines()
    except Exception:
        return ""

    return ANSI_RE.sub("", "".join(lines[-max_lines:]))
