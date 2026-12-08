from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

import storage
from models.events import EventData

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory=Path(__file__).resolve().parents[1] / "templates")


@router.get("/")
async def home(request: Request):
    return RedirectResponse(request.url_for("catalog"), status_code=303)


@router.get("/playtests", response_class=HTMLResponse)
async def catalog(request: Request, q: Annotated[str, Query(max_length=120)] = ""):
    events = await storage.list_all()
    query = q.strip().casefold()
    filtered = [event for event in events if query in f"{event.game} {event.title}".casefold()]
    return templates.TemplateResponse(request, "catalog.html", {"events": filtered, "q": q})


@router.get("/playtests/new", response_class=HTMLResponse)
async def create_form(request: Request):
    return templates.TemplateResponse(request, "form.html")


@router.post("/playtests/new")
async def create_playtest(request: Request, data: Annotated[EventData, Form()]):
    event = await storage.create(data)
    return RedirectResponse(request.url_for("details", event_id=event.id), status_code=303)


@router.get("/playtests/{event_id}", response_class=HTMLResponse)
async def details(request: Request, event_id: str):
    event = await storage.get(event_id)
    if event is None:
        return templates.TemplateResponse(request, "missing.html", status_code=404)
    return templates.TemplateResponse(request, "details.html", {"event": event})
