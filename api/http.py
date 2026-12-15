from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse
from typing import Optional
from database.selectors import (
    get_fresh_http_services,
    get_http_services_by_provider,
    get_latest_http_services,
)
from .serializers import serialize_http

router = APIRouter()


@router.get("/api/http/fresh", tags=["HTTP"])
def all_http_fresh(json: Optional[bool] = Query(False)):
    fresh_https = get_fresh_http_services()
    if json:
        result = [serialize_http(obj) for obj in fresh_https]
        return result

    response = "\n".join([f"{fresh_http.url}" for fresh_http in fresh_https])
    return PlainTextResponse(response)


@router.get("/api/http/provider/{provider}", tags=["HTTP"])
def all_http_provider(provider: str, json: Optional[bool] = Query(False)):
    https = get_http_services_by_provider(provider)
    if json:
        result = [serialize_http(obj) for obj in https]
        return result
    response = "\n".join([obj.subdomain for obj in https if obj])
    return PlainTextResponse(response)


@router.get("/api/http/all", tags=["HTTP"])
def all_http(json: Optional[bool] = Query(False)):
    https_obj = get_latest_http_services()

    if json:
        result = [serialize_http(obj) for obj in https_obj]
        return result
    response = "\n".join([f"{obj.subdomain}" for obj in https_obj])
    return PlainTextResponse(response)
