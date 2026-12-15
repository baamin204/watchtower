from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse
from typing import Optional

from database.selectors import (
    get_all_ports,
    get_fresh_ports,
    get_ports_by_domain,
    get_ports_by_program,
)
from .serializers import serialize_port

router = APIRouter()


@router.get("/api/ports/all", tags=["Ports"])
def all_ports(json: Optional[bool] = Query(False)):
    ports = get_all_ports()
    if json:
        return [serialize_port(obj) for obj in ports]
    response = "\n".join([f"{obj.subdomain}:{obj.port}" for obj in ports])
    return PlainTextResponse(response)


@router.get("/api/ports/fresh", tags=["Ports"])
def all_ports_fresh(json: Optional[bool] = Query(False)):
    ports = get_fresh_ports()
    if json:
        return [serialize_port(obj) for obj in ports]
    response = "\n".join([f"{obj.subdomain}:{obj.port}" for obj in ports])
    return PlainTextResponse(response)


@router.get("/api/ports/domain/{domain}", tags=["Ports"])
def ports_of_domain(domain: str, json: Optional[bool] = Query(False)):
    ports = get_ports_by_domain(domain)
    if json:
        return [serialize_port(obj) for obj in ports]
    response = "\n".join([f"{obj.ip}:{obj.port}" for obj in ports])
    return PlainTextResponse(response)


@router.get("/api/ports/program/{program_name}", tags=["Ports"])
def ports_of_program(program_name: str, json: Optional[bool] = Query(False)):
    ports = get_ports_by_program(program_name)
    if json:
        return [serialize_port(obj) for obj in ports]
    response = "\n".join([f"{obj.subdomain}:{obj.port}" for obj in ports])
    return PlainTextResponse(response)
