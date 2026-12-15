from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse
from typing import Optional
from database.selectors import (
    get_all_lives,
    get_all_lives_fresh,
    get_lives_by_provider,
    get_good_lives,
    get_single_subdomain,
    get_single_live,
)
from .serializers import serialize_live_subdomains

router = APIRouter()


@router.get("/api/lives/all", tags=["Lives"])
async def all_lives(json: Optional[bool] = Query(False)):
    lives_obj = get_all_lives()
    if json:
        result = [serialize_live_subdomains(obj) for obj in lives_obj]
        return result
    response = "\n".join([f"{live_obj.subdomain}" for live_obj in lives_obj])
    return PlainTextResponse(response)


@router.get("/api/lives/fresh", tags=["Lives"])
async def all_lives_fresh(json: Optional[bool] = Query(False)):
    fresh_lives = get_all_lives_fresh()
    if json:
        result = [serialize_live_subdomains(obj) for obj in fresh_lives]
        return result
    response = "\n".join([f"{fresh_live.subdomain}" for fresh_live in fresh_lives])
    return PlainTextResponse(response)


@router.get("/api/lives/provider/{provider}", tags=["Lives"])
async def all_lives_provider(provider: str, json: Optional[bool] = Query(False)):
    lives = get_lives_by_provider(provider)
    if json:
        result = [serialize_live_subdomains(obj) for obj in lives]
        return result
    response = "\n".join([live.subdomain for live in lives if live])
    return PlainTextResponse(response)


@router.get("/api/lives/good", tags=["Lives"])
async def all_lives_good(json: Optional[bool] = Query(False)):
    lives = get_good_lives()
    if json:
        result = [serialize_live_subdomains(obj) for obj in lives]
        return result
    response = "\n".join([live.subdomain for live in lives if live])
    return PlainTextResponse(response)


@router.get("/api/live/subdomain/{sundomain}", tags=["Lives"])
def all_live_single(sundomain: str):

    live_obj = get_single_live(subdomain=sundomain)
    subdomain_obj = get_single_subdomain(subdomain=sundomain)

    if live_obj and subdomain_obj:

        return {
            "program_name": live_obj.program_name,
            "subdomain": live_obj.subdomain,
            "scope": live_obj.scope,
            "ips": live_obj.ips or [],
            "tag": live_obj.tag,
            "providers": subdomain_obj.providers or [],
            "created_date": (
                live_obj.created_date.isoformat() if live_obj.created_date else None
            ),
            "last_update": (
                live_obj.last_update.isoformat() if live_obj.last_update else None
            ),
        }

    return f"{sundomain} not found"
