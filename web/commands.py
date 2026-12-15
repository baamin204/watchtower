import sys

from config import config


# Always launch stage scripts with the same interpreter that runs the UI
# (the project .venv after ./install.sh), never a random system python3.
PYTHON = sys.executable or "python3"


ENUM_SCRIPTS = [
    "enum/watch_crtsh.py",
    "enum/watch_subfinder.py",
    "enum/watch_abuseipdb.py",
    "enum/watch_wayback.py",
    "enum/watch_gau.py",
    "enum/watch_chaos.py",
]

STAGE_SCRIPTS = {
    "ns": "ns/watch_ns.py",
    "dns": "dns/watch_dns_full.py",
    "http": "http/watch_http.py",
    "ports": "ports/watch_ports.py",
    "nuclei": "nuclei/watch_nuclei.py",
}

ALL_STAGE_SCRIPTS = {
    "sync": "programs/watch_sync_programs.py",
    "enum": "enum/watch_enum_all.py",
    "ns": "ns/watch_ns_all.py",
    "dns": "dns/watch_dns_full_all.py",
    "http": "http/watch_http_all.py",
    "ports": "ports/watch_ports_all.py",
    "nuclei": "nuclei/watch_nuclei_all.py",
}

STAGE_LABELS = {
    "full": "Full pipeline",
    "sync": "Sync programs",
    "enum": "Subdomain enumeration",
    "ns": "DNS resolve + IP tag",
    "dns": "Full DNS records + AXFR",
    "http": "HTTP probe",
    "ports": "Port scan (naabu)",
    "nuclei": "Nuclei scan",
    "tools": "Update recon tools",
}

STAGE_ORDER = ["full", "sync", "enum", "ns", "dns", "http", "ports", "nuclei"]


def stage_label(value):
    """Turn "ns,dns" into "DNS resolve + IP tag, Full DNS records + AXFR"."""
    if not value:
        return ""
    return ", ".join(
        STAGE_LABELS.get(part, part) for part in value.split(",") if part
    )

# Ad-hoc runs are one-off domains, so "sync programs" makes no sense there.
ADHOC_STAGE_ORDER = ["full", "enum", "ns", "dns", "http", "ports", "nuclei"]

# Real stages that can be mixed with the checkbox picker (no "full").
PIPELINE_STAGES = ["sync", "enum", "ns", "dns", "http", "ports", "nuclei"]


def watch_dir():
    path = config().get("WATCH_DIR") or ""
    if not path.endswith("/"):
        path += "/"
    return path


def build_command(program=None, stage="full", scope="", sync=True):
    """Build the zsh command for a stage, optionally limited to one program/scope."""
    wd = watch_dir()

    if program is None:
        if stage == "full":
            return "\n".join(
                [PYTHON + " " + wd + script for script in ALL_STAGE_SCRIPTS.values()]
            )
        return PYTHON + " " + wd + ALL_STAGE_SCRIPTS[stage]

    scopes = [scope] if scope else list(program.scopes)
    lines = []

    if stage == "sync":
        return PYTHON + " " + wd + "programs/watch_sync_programs.py"

    if stage == "full" and sync:
        lines.append(PYTHON + " " + wd + "programs/watch_sync_programs.py")

    if stage in ("full", "enum"):
        for current_scope in scopes:
            for script in ENUM_SCRIPTS:
                lines.append(PYTHON + " " + wd + script + " " + current_scope)

    if stage == "full":
        for name in ("ns", "dns", "http", "ports", "nuclei"):
            for current_scope in scopes:
                lines.append(
                    PYTHON + " " + wd + STAGE_SCRIPTS[name] + " " + current_scope
                )
    elif stage != "enum":
        for current_scope in scopes:
            lines.append(
                PYTHON + " " + wd + STAGE_SCRIPTS[stage] + " " + current_scope
            )

    return "\n".join(lines)


def build_pipeline_command(program=None, selected=None, scopes=None, sync=True):
    """
    Build one zsh script for an arbitrary selection of stages.

    selected is a list of stage names ("sync", "enum", "ns", ...). The stages
    are always emitted in pipeline order, regardless of checkbox order.
    "full" is accepted as a shortcut for every stage.

    scopes limits the run to a subset of the program's scopes. An empty list
    (or unknown values) means "every scope of the program", which keeps the
    old single-scope / all-scopes behaviour.
    """
    wd = watch_dir()
    selected = list(selected or [])

    if "full" in selected:
        chosen = [name for name in PIPELINE_STAGES if sync or name != "sync"]
    else:
        chosen = [name for name in PIPELINE_STAGES if name in selected]
        if not sync and "sync" in chosen:
            chosen.remove("sync")

    if program is None:
        return "\n".join(
            PYTHON + " " + wd + ALL_STAGE_SCRIPTS[name] for name in chosen
        )

    chosen_scopes = [name for name in (scopes or []) if name in program.scopes]
    if not chosen_scopes:
        chosen_scopes = list(program.scopes)
    lines = []

    for name in chosen:
        if name == "sync":
            lines.append(PYTHON + " " + wd + "programs/watch_sync_programs.py")
        elif name == "enum":
            for current_scope in chosen_scopes:
                for script in ENUM_SCRIPTS:
                    lines.append(PYTHON + " " + wd + script + " " + current_scope)
        else:
            for current_scope in chosen_scopes:
                lines.append(
                    PYTHON + " " + wd + STAGE_SCRIPTS[name] + " " + current_scope
                )

    return "\n".join(lines)


def valid_scopes(program, requested):
    """Return the requested scopes that really belong to the program."""
    if not program:
        return []
    return [name for name in (requested or []) if name in program.scopes]


def scope_label(values):
    """Runs.scope stores a comma-joined list; "all" stays empty."""
    if not values:
        return ""
    return ",".join(values)
