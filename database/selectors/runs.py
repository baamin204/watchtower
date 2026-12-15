from database.models import Runs


def get_all_runs(limit=100):
    return Runs.objects().order_by("-created_date")[:limit]


def get_run(run_id):
    try:
        return Runs.objects(id=run_id).first()
    except Exception:
        # invalid ObjectId from a hand-edited URL
        return None


def get_runs_by_program(program_name, limit=50):
    return Runs.objects(program_name=program_name).order_by("-created_date")[:limit]


def get_running_runs():
    return Runs.objects(status__in=["queued", "running"])
