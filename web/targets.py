import json
import os
import re

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from config import config
from database.models import Programs
from database.selectors import get_program_counts, get_target_programs
from database.services import delete_program, upsert_program
from web.routes import render, templates, ui_context


router = APIRouter(include_in_schema=False)

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
SCOPE_RE = re.compile(
    r"^(\*\.)?([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$", re.IGNORECASE
)

ERRORS = {
    "invalid_name": "Program name must be 1-64 chars: letters, digits, dot, dash or underscore.",
    "exists": "A program with that name already exists.",
    "adhoc": "That name belongs to an ad-hoc recon domain. Delete it from the Ad-hoc page first.",
    "no_scopes": "Add at least one scope.",
    "invalid_scope": "One of the scopes is not a valid domain: ",
}


def _programs_dir():
    path = os.path.join(config().get("WATCH_DIR"), "programs")
    if not os.path.isdir(path):
        os.makedirs(path)
    return path


def _json_path(program_name):
    if not NAME_RE.match(program_name):
        return None
    return os.path.join(_programs_dir(), program_name + ".json")


def _write_json(program_name, scopes, ooscopes):
    path = _json_path(program_name)
    if not path:
        return

    with open(path, "w") as program_file:
        json.dump(
            {
                "program_name": program_name,
                "scopes": scopes,
                "ooscopes": ooscopes,
            },
            program_file,
            indent=4,
        )
        program_file.write("\n")


def _delete_json(program_name):
    path = _json_path(program_name)
    if not path:
        return
    try:
        os.remove(path)
    except OSError:
        pass


def _split_lines(value):
    """Split a textarea into a clean, de-duplicated list."""
    items = []
    for line in (value or "").replace(",", "\n").splitlines():
        item = line.strip().lower().rstrip(".")
        if item and item not in items:
            items.append(item)
    return items


@router.get("/targets", response_class=HTMLResponse)
def targets_page(request: Request, edit: str = "", error: str = ""):
    programs = []
    for program in get_target_programs():
        programs.append(
            {
                "program": program,
                "counts": get_program_counts(program.program_name),
            }
        )

    editing = Programs.objects(program_name=edit).first() if edit else None
    if editing and (editing.config or {}).get("adhoc"):
        editing = None

    message = ERRORS.get(error, "")
    if error.startswith("invalid_scope:"):
        message = ERRORS["invalid_scope"] + error.split(":", 1)[1]

    return render(request, "targets.html",
        ui_context(request, programs=programs, edit=editing, error=message),
    )


@router.post("/targets/save")
def save_target(
    program_name: str = Form(...),
    original_name: str = Form(""),
    scopes: str = Form(""),
    ooscopes: str = Form(""),
):
    program_name = program_name.strip().lower()
    original_name = original_name.strip().lower()
    scope_list = _split_lines(scopes)
    ooscope_list = _split_lines(ooscopes)

    if not NAME_RE.match(program_name):
        return RedirectResponse(url="/targets?error=invalid_name", status_code=303)

    if not scope_list:
        return RedirectResponse(url="/targets?error=no_scopes", status_code=303)

    for scope in scope_list:
        if not SCOPE_RE.match(scope):
            return RedirectResponse(
                url="/targets?error=invalid_scope:" + scope, status_code=303
            )

    existing = Programs.objects(program_name=program_name).first()
    if existing and (existing.config or {}).get("adhoc"):
        return RedirectResponse(url="/targets?error=adhoc", status_code=303)

    if not original_name and existing:
        return RedirectResponse(url="/targets?error=exists", status_code=303)

    if original_name and original_name != program_name:
        # renaming: drop the old record + JSON file
        _delete_json(original_name)
        delete_program(original_name, delete_data=False)

    upsert_program(program_name, scope_list, ooscope_list, existing.config if existing else {})
    _write_json(program_name, scope_list, ooscope_list)

    return RedirectResponse(url="/targets", status_code=303)


@router.post("/targets/{program_name}/delete")
def delete_target(program_name: str, delete_data: str = Form("")):
    program = Programs.objects(program_name=program_name).first()
    if program:
        delete_program(program_name, delete_data=bool(delete_data))
        _delete_json(program_name)

    return RedirectResponse(url="/targets", status_code=303)
