import re
from typing import List

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from database.models import Programs
from database.selectors import (
    get_adhoc_programs,
    get_program_counts,
    get_target_programs,
    is_adhoc,
)
from database.services import delete_program, upsert_program
from web import runner
from web.commands import ADHOC_STAGE_ORDER, PIPELINE_STAGES, build_pipeline_command
from web.detail import DEFAULT_PER_PAGE, TABS
from web.routes import detail_context, render, templates, ui_context


router = APIRouter(include_in_schema=False)

DOMAIN_RE = re.compile(
    r"^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$", re.IGNORECASE
)


def _find_conflict(domain):
    """Return a target program that already owns this exact scope, if any."""
    for program in get_target_programs():
        if domain in program.scopes:
            return program
    return None


@router.get("/adhoc", response_class=HTMLResponse)
def adhoc_page(request: Request, error: str = ""):
    items = []
    for program in get_adhoc_programs():
        items.append(
            {
                "program": program,
                "counts": get_program_counts(program.program_name),
            }
        )

    return render(request, "adhoc.html",
        ui_context(
            request,
            items=items,
            stage_order=ADHOC_STAGE_ORDER,
            error=error,
        ),
    )


@router.post("/adhoc/start")
def adhoc_start(
    domain: str = Form(...),
    stage: str = Form(""),
    stages: List[str] = Form([]),
):
    domain = domain.strip().lower().rstrip(".")

    if not DOMAIN_RE.match(domain):
        return RedirectResponse(url="/adhoc?error=invalid", status_code=303)

    selected = [
        name for name in stages if name in PIPELINE_STAGES or name == "full"
    ]
    if not selected and stage in ADHOC_STAGE_ORDER:
        selected = [stage]
    if not selected:
        return RedirectResponse(url="/adhoc?error=stage", status_code=303)

    conflict = _find_conflict(domain)
    if conflict:
        return RedirectResponse(
            url="/adhoc?error=scope:" + conflict.program_name, status_code=303
        )

    existing = Programs.objects(program_name=domain).first()
    if existing and not is_adhoc(existing):
        return RedirectResponse(url="/adhoc?error=target", status_code=303)

    if not existing:
        # A one-off domain still needs a program record, because every stage
        # looks its scope up in Programs. The adhoc flag keeps it out of the
        # target list and dashboard.
        upsert_program(domain, [domain], [], {"adhoc": True})
        existing = Programs.objects(program_name=domain).first()

    command = build_pipeline_command(existing, selected, sync=False)
    run_id = runner.start_run(
        stage=",".join(selected),
        command=command,
        program_name=domain,
        scope=domain,
    )

    if not run_id:
        return RedirectResponse(url="/adhoc?error=busy", status_code=303)

    return RedirectResponse(url="/runs/" + run_id, status_code=303)


@router.get("/adhoc/{domain}", response_class=HTMLResponse)
def adhoc_detail(
    request: Request,
    domain: str,
    tab: str = "subdomains",
    q: str = "",
    status: str = "all",
    tech: str = "",
    title: str = "",
    cdn: str = "",
    fresh: str = "",
    page: int = 1,
    per_page: int = DEFAULT_PER_PAGE,
):
    program = Programs.objects(program_name=domain).first()
    if not program or not is_adhoc(program):
        raise HTTPException(status_code=404, detail="ad-hoc domain not found")

    context = detail_context(
        domain,
        tab=tab,
        q=q,
        status=status,
        tech=tech,
        title=title,
        cdn=cdn,
        fresh=fresh,
        page=page,
        per_page=per_page,
    )

    return render(request, "program.html",
        ui_context(
            request,
            program=program,
            counts=get_program_counts(domain),
            tabs=TABS,
            base_path="/adhoc/" + domain,
            stage_order=ADHOC_STAGE_ORDER,
            adhoc=True,
            **context
        ),
    )


@router.post("/adhoc/{domain}/delete")
def adhoc_delete(domain: str):
    program = Programs.objects(program_name=domain).first()
    if program and is_adhoc(program):
        delete_program(domain, delete_data=True)

    return RedirectResponse(url="/adhoc", status_code=303)
