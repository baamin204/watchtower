from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse
from typing import Optional
from database.selectors import (
    get_subdomains_of_domain,
    get_subdomains_of_program,
    get_all_subdomains,
)
from .serializers import serialize_subdomains

router = APIRouter()


@router.get("/api/subdomains/domain/{domain}", tags=["Subdomains"])
async def subdomains_of_domain(domain: str, json: Optional[bool] = Query(False)):
    obj_subdomains = get_subdomains_of_domain(domain)
    if json:
        result = [serialize_subdomains(obj) for obj in obj_subdomains]
        return result
    response = "\n".join([f"{obj_sub.subdomain}" for obj_sub in obj_subdomains])
    return PlainTextResponse(response)


@router.get("/api/subdomains/program/{p_name}", tags=["Subdomains"])
async def subdomains_of_program(p_name: str, json: Optional[bool] = Query(False)):
    obj_subdomains = get_subdomains_of_program(p_name)
    if json:
        result = [serialize_subdomains(obj) for obj in obj_subdomains]
        return result
    response = "\n".join([f"{obj_sub.subdomain}" for obj_sub in obj_subdomains])
    return PlainTextResponse(response)


@router.get("/api/subdomains/all", tags=["Subdomains"])
async def all_subdomains(json: Optional[bool] = Query(False)):
    obj_subdomains = get_all_subdomains()
    if json:
        result = [serialize_subdomains(obj) for obj in obj_subdomains]
        return result
    response = "\n".join([f"{obj_sub.subdomain}" for obj_sub in obj_subdomains])
    return PlainTextResponse(response)
