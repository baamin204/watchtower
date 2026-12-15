from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse
from typing import Optional

from database.selectors import (
    get_all_dns_records,
    get_dns_records_by_domain,
    get_dns_records_by_program,
    get_dns_records_by_subdomain,
    get_fresh_dns_records,
)
from .serializers import serialize_dns_record

router = APIRouter()


@router.get("/api/dns/all", tags=["DNS"])
def all_dns_records(json: Optional[bool] = Query(False)):
    records = get_all_dns_records()
    if json:
        return [serialize_dns_record(obj) for obj in records]
    response = "\n".join(
        [f"{obj.subdomain}\t{obj.record_type}\t{obj.value}" for obj in records]
    )
    return PlainTextResponse(response)


@router.get("/api/dns/fresh", tags=["DNS"])
def all_dns_records_fresh(json: Optional[bool] = Query(False)):
    records = get_fresh_dns_records()
    if json:
        return [serialize_dns_record(obj) for obj in records]
    response = "\n".join(
        [f"{obj.subdomain}\t{obj.record_type}\t{obj.value}" for obj in records]
    )
    return PlainTextResponse(response)


@router.get("/api/dns/domain/{domain}", tags=["DNS"])
def dns_records_of_domain(domain: str, json: Optional[bool] = Query(False)):
    records = get_dns_records_by_domain(domain)
    if json:
        return [serialize_dns_record(obj) for obj in records]
    response = "\n".join(
        [f"{obj.subdomain}\t{obj.record_type}\t{obj.value}" for obj in records]
    )
    return PlainTextResponse(response)


@router.get("/api/dns/program/{program_name}", tags=["DNS"])
def dns_records_of_program(program_name: str, json: Optional[bool] = Query(False)):
    records = get_dns_records_by_program(program_name)
    if json:
        return [serialize_dns_record(obj) for obj in records]
    response = "\n".join(
        [f"{obj.subdomain}\t{obj.record_type}\t{obj.value}" for obj in records]
    )
    return PlainTextResponse(response)


@router.get("/api/dns/subdomain/{subdomain}", tags=["DNS"])
def dns_records_of_subdomain(subdomain: str, json: Optional[bool] = Query(False)):
    records = get_dns_records_by_subdomain(subdomain)
    if json:
        return [serialize_dns_record(obj) for obj in records]
    response = "\n".join(
        [f"{obj.record_type}\t{obj.value}" for obj in records]
    )
    return PlainTextResponse(response)
