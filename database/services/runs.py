from database.models import Runs
from datetime import datetime


def create_run(stage, command, program_name="", scope="", log_path=""):
    run = Runs(
        program_name=program_name or "",
        scope=scope or "",
        stage=stage,
        command=command,
        status="queued",
        log_path=log_path or "",
        created_date=datetime.now(),
    )
    run.save()
    return run


def start_run(run):
    run.status = "running"
    run.started_at = datetime.now()
    run.save()
    return run


def finish_run(run, status, exit_code=None):
    run.status = status
    if exit_code is not None:
        run.exit_code = exit_code
    run.finished_at = datetime.now()
    run.save()
    return run


def mark_stale_runs():
    """Any run left as queued/running after a server restart is dead."""
    stale = Runs.objects(status__in=["queued", "running"])
    count = 0
    for run in stale:
        run.status = "failed"
        run.finished_at = datetime.now()
        run.save()
        count += 1
    return count
