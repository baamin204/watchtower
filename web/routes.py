import inspect
import os
from typing import List
from urllib.parse import urlencode

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from config import config
from database.models import Programs
from database.selectors import (
    get_all_runs,
    get_fresh_dns_records,
    get_fresh_http_services,
    get_fresh_ports,
    get_fresh_subdomains,
    get_all_lives_fresh,
    get_program_counts,
    get_run,
    get_target_programs,
)
from web import runner
from web.commands import (
    PIPELINE_STAGES,
    STAGE_LABELS,
    STAGE_ORDER,
    build_pipeline_command,
    scope_label,
    stage_label,
    valid_scopes,
)
from web.detail import (
    DEFAULT_PER_PAGE,
    PER_PAGE_CHOICES,
    ROW_LIMIT,
    STATUS_FILTERS,
    TABS,
    build_query,
    paginate,
)


TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

router = APIRouter(include_in_schema=False)
templates.env.filters["stage_label"] = stage_label


def render(request, name, context):
    """Render a template on both old (Starlette < 0.29) and new Starlette APIs."""
    try:
        params = list(inspect.signature(templates.TemplateResponse).parameters)
    except (TypeError, ValueError):
        params = []
    if params and params[0] == "request":
        return templates.TemplateResponse(request, name, context)
    return templates.TemplateResponse(name, context)


def ui_context(request, **kwargs):
    settings = config()
    context = {
        "request": request,
        "stages": STAGE_LABELS,
        "stage_order": STAGE_ORDER,
        "active_run": runner.active_run_id(),
        "row_limit": ROW_LIMIT,
        "brand": {
            "name": settings.get("AUTHOR_NAME", "AM\u00a1N"),
            "url": settings.get("AUTHOR_URL", ""),
        },
    }
    context.update(kwargs)
    return context


def detail_context(
    program_name,
    tab="subdomains",
    q="",
    status="all",
    tech="",
    title="",
    cdn="",
    fresh="",
    page=1,
    per_page=DEFAULT_PER_PAGE,
):
    """Filters + pagination context shared by /program and /adhoc detail pages."""
    query = build_query(
        program_name,
        tab,
        q=q,
        status=status,
        tech=tech,
        title=title,
        cdn=bool(cdn),
        fresh=bool(fresh),
    )

    if query is None:
        tab = "subdomains"
        query = build_query(program_name, tab, q=q)

    rows, total, page, per_page, total_pages = paginate(
        query, page=page, per_page=per_page
    )

    params = {"tab": tab}
    if q:
        params["q"] = q
    if status != "all":
        params["status"] = status
    if tech:
        params["tech"] = tech
    if title:
        params["title"] = title
    if cdn:
        params["cdn"] = "1"
    if fresh:
        params["fresh"] = "1"
    params["per_page"] = per_page

    return {
        "tab": tab,
        "q": q,
        "status": status,
        "tech": tech,
        "title": title,
        "cdn": bool(cdn),
        "fresh": bool(fresh),
        "rows": rows,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
        "per_page_choices": PER_PAGE_CHOICES,
        "status_filters": STATUS_FILTERS,
        "filters_query": urlencode(params),
    }


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    programs = []
    totals = {"subdomains": 0, "public_lives": 0, "http": 0}
    for program in get_target_programs():
        counts = get_program_counts(program.program_name)
        for key in totals:
            totals[key] += counts[key]
        programs.append({"program": program, "counts": counts})

    return render(request, "index.html", ui_context(request, programs=programs, totals=totals)
    )


@router.get("/program/{program_name}", response_class=HTMLResponse)
def program_detail(
    request: Request,
    program_name: str,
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
    program = Programs.objects(program_name=program_name).first()
    if not program:
        raise HTTPException(status_code=404, detail="program not found")

    context = detail_context(
        program_name,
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
            counts=get_program_counts(program_name),
            tabs=TABS,
            base_path="/program/" + program_name,
            **context
        ),
    )


@router.get("/runs", response_class=HTMLResponse)
def runs_page(request: Request, busy: str = ""):
    return render(request, "runs.html",
        ui_context(request, runs=get_all_runs(limit=100), busy=busy),
    )


@router.get("/runs/{run_id}", response_class=HTMLResponse)
def run_detail(request: Request, run_id: str):
    run = get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")

    running = run.status in ("queued", "running")

    return render(request, "run_detail.html",
        ui_context(
            request,
            run=run,
            running=running,
            log=runner.read_log(run.log_path),
            stage_label=stage_label(run.stage),
        ),
    )


@router.get("/runs/{run_id}/log", response_class=HTMLResponse)
def run_log(request: Request, run_id: str):
    run = get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")

    running = run.status in ("queued", "running")

    return render(request, "_log.html",
        {
            "request": request,
            "run": run,
            "running": running,
            "log": runner.read_log(run.log_path),
        },
    )


@router.get("/changes", response_class=HTMLResponse)
def changes_page(request: Request):
    fresh_subdomains = list(get_fresh_subdomains().order_by("-created_date")[:ROW_LIMIT])
    fresh_lives = list(get_all_lives_fresh().order_by("-created_date")[:ROW_LIMIT])
    fresh_http = list(get_fresh_http_services().order_by("-created_date")[:ROW_LIMIT])
    fresh_ports = list(get_fresh_ports().order_by("-created_date")[:ROW_LIMIT])
    fresh_dns = get_fresh_dns_records()

    return render(request, "changes.html",
        ui_context(
            request,
            fresh_subdomains=fresh_subdomains,
            fresh_lives=fresh_lives,
            fresh_http=fresh_http,
            fresh_ports=fresh_ports,
            fresh_dns_count=fresh_dns.count(),
        ),
    )


@router.post("/runs/start")
def start_run(
    program_name: str = Form(...),
    stage: str = Form(""),
    stages: List[str] = Form([]),
    scopes: List[str] = Form([]),
    scope: str = Form(""),
    run_mode: str = Form(""),
):
    selected = [name for name in stages if name in PIPELINE_STAGES or name == "full"]

    if run_mode == "full":
        selected = ["full"]

    # Backwards compatibility with the old single-stage forms.
    if not selected and (stage in PIPELINE_STAGES or stage == "full"):
        selected = [stage]

    if not selected:
        raise HTTPException(status_code=400, detail="select at least one stage")

    if program_name == "__all__":
        command = build_pipeline_command(program=None, selected=selected)
        run_id = runner.start_run(
            stage=",".join(selected),
            command=command,
            program_name="ALL",
            scope="",
        )
    else:
        program = Programs.objects(program_name=program_name).first()
        if not program:
            raise HTTPException(status_code=404, detail="program not found")

        # Checkboxes post "scopes"; old forms posted a single "scope" value.
        requested = [name for name in scopes if name]
        if not requested and scope:
            requested = [scope]
        chosen = valid_scopes(program, requested)
        if requested and not chosen:
            raise HTTPException(status_code=400, detail="scope not in program")

        command = build_pipeline_command(program, selected, scopes=chosen)
        # "All scopes" stays empty so the runs list keeps saying nothing extra.
        label = "" if set(chosen) == set(program.scopes) else scope_label(chosen)
        run_id = runner.start_run(
            stage=",".join(selected),
            command=command,
            program_name=program.program_name,
            scope=label,
        )

    if not run_id:
        return RedirectResponse(url="/runs?busy=1", status_code=303)

    return RedirectResponse(url="/runs/" + run_id, status_code=303)


@router.post("/runs/{run_id}/stop")
def stop_run(run_id: str):
    runner.stop_run(run_id)
    return RedirectResponse(url="/runs/" + run_id, status_code=303)


@router.post("/tools/update")
def update_tools():
    """Install/update every Go recon tool to the latest version in the background."""
    wd = config().get("WATCH_DIR") or ""
    if not wd.endswith("/"):
        wd += "/"
    command = "bash " + wd + "scripts/install_tools.sh"
    run_id = runner.start_run(
        stage="tools",
        command=command,
        program_name="TOOLS",
        scope="",
    )
    if not run_id:
        return RedirectResponse(url="/runs?busy=1", status_code=303)
    return RedirectResponse(url="/runs/" + run_id, status_code=303)
