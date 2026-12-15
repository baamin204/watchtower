from fastapi import APIRouter, HTTPException
from typing import Optional

from database.selectors import get_all_runs, get_run
from .serializers import serialize_run

router = APIRouter()


@router.get("/api/runs/all", tags=["Runs"])
def all_runs(limit: Optional[int] = 100):
    runs = get_all_runs(limit=limit)
    return [serialize_run(obj) for obj in runs]


@router.get("/api/runs/{run_id}", tags=["Runs"])
def single_run(run_id: str):
    run = get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    return serialize_run(run)
