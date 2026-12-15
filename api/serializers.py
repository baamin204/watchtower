def serialize_programs(program):
    return {
        "program_name": program.program_name,
        "created_date": (
            program.created_date.isoformat() if program.created_date else None
        ),
        "config": program.config or {},
        "scopes": program.scopes or [],
        "ooscopes": program.ooscopes or [],
    }


def serialize_subdomains(subdomain):
    return {
        "program_name": subdomain.program_name,
        "subdomain": subdomain.subdomain,
        "scope": subdomain.scope,
        "providers": subdomain.providers or [],
        "created_date": (
            subdomain.created_date.isoformat() if subdomain.created_date else None
        ),
        "last_update": (
            subdomain.last_update.isoformat() if subdomain.last_update else None
        ),
    }


def serialize_live_subdomains(live_subdomain):
    return {
        "program_name": live_subdomain.program_name,
        "subdomain": live_subdomain.subdomain,
        "scope": live_subdomain.scope,
        "ips": live_subdomain.ips or [],
        "tag": live_subdomain.tag,
        "created_date": (
            live_subdomain.created_date.isoformat()
            if live_subdomain.created_date
            else None
        ),
        "last_update": (
            live_subdomain.last_update.isoformat()
            if live_subdomain.last_update
            else None
        ),
    }


def serialize_http(http):
    return {
        "program_name": http.program_name,
        "subdomain": http.subdomain,
        "scope": http.scope,
        "ips": http.ips or [],
        "tech": http.tech or [],
        "title": http.title,
        "status_code": http.status_code or [],
        "headers": http.headers or {},
        "url": http.url,
        "final_url": http.final_url,
        "favicon": http.favicon,
        "created_date": http.created_date.isoformat() if http.created_date else None,
        "last_update": http.last_update.isoformat() if http.last_update else None,
    }


def serialize_port(port):
    return {
        "program_name": port.program_name,
        "subdomain": port.subdomain,
        "scope": port.scope,
        "ip": port.ip,
        "port": port.port,
        "protocol": port.protocol,
        "service": port.service or "",
        "created_date": port.created_date.isoformat() if port.created_date else None,
        "last_update": port.last_update.isoformat() if port.last_update else None,
    }


def serialize_dns_record(record):
    return {
        "program_name": record.program_name,
        "subdomain": record.subdomain,
        "scope": record.scope,
        "record_type": record.record_type,
        "value": record.value,
        "source": record.source or "",
        "created_date": record.created_date.isoformat() if record.created_date else None,
        "last_update": record.last_update.isoformat() if record.last_update else None,
    }


def serialize_run(run):
    return {
        "id": str(run.id),
        "program_name": run.program_name or "",
        "scope": run.scope or "",
        "stage": run.stage,
        "command": run.command or "",
        "status": run.status,
        "exit_code": run.exit_code,
        "log_path": run.log_path or "",
        "created_date": run.created_date.isoformat() if run.created_date else None,
        "started_at": run.started_at.isoformat() if run.started_at else None,
        "finished_at": run.finished_at.isoformat() if run.finished_at else None,
    }

