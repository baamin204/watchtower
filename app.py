import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from api.lives import router as lives_router
from api.programs import router as programs_router
from api.subdomains import router as subdomains_router
from api.http import router as http_router
from api.ports import router as ports_router
from api.dns import router as dns_router
from api.runs import router as runs_router

from database.services import mark_stale_runs
from web.routes import router as web_router
from web.targets import router as targets_router
from web.adhoc import router as adhoc_router
from config import config


_settings = config()


@asynccontextmanager
async def lifespan(_app):
    stale = mark_stale_runs()
    if stale:
        print(f"[startup] marked {stale} interrupted run(s) as failed")
    yield


app = FastAPI(
    title="watchtower v2",
    description="Wide recon / attack-surface monitoring API.",
    version="2.0.0",
    contact={
        "name": _settings.get("AUTHOR_NAME", "AM\u00a1N"),
        **({"url": _settings["AUTHOR_URL"]} if _settings.get("AUTHOR_URL") else {}),
    },
    lifespan=lifespan,
)


@app.middleware("http")
async def _no_store_html(request, call_next):
    """Keep the UI fresh: never let the browser serve a stale HTML page."""
    response = await call_next(request)
    if response.headers.get("content-type", "").startswith("text/html"):
        response.headers["Cache-Control"] = "no-store, max-age=0"
    return response

# read-only API
app.include_router(lives_router)
app.include_router(programs_router)
app.include_router(subdomains_router)
app.include_router(http_router)
app.include_router(ports_router)
app.include_router(dns_router)
app.include_router(runs_router)

# local web UI
app.include_router(web_router)
app.include_router(targets_router)
app.include_router(adhoc_router)
app.mount(
    "/static",
    StaticFiles(directory=os.path.join(os.path.dirname(__file__), "web", "static")),
    name="static",
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=5050, log_level="info")
