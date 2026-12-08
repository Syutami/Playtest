from fastapi import APIRouter, HTTPException

from models.events import Event, EventData
import storage

router = APIRouter(prefix="/event", tags=["Плейтесты"])


@router.post("/new", response_model=Event, status_code=201)
async def create_event(data: EventData):
    return await storage.create(data)


@router.get("/", response_model=list[Event])
async def list_events():
    return await storage.list_all()


@router.get("/{event_id}", response_model=Event)
async def get_event(event_id: str):
    event = await storage.get(event_id)
    if event is None:
        raise HTTPException(404, "Плейтест не найден")
    return event


@router.put("/{event_id}", response_model=Event)
async def update_event(event_id: str, data: EventData):
    event = await storage.update(event_id, data)
    if event is None:
        raise HTTPException(404, "Плейтест не найден")
    return event


@router.delete("/{event_id}")
async def delete_event(event_id: str):
    if not await storage.delete(event_id):
        raise HTTPException(404, "Плейтест не найден")
    return {"message": "Плейтест удалён"}


@router.delete("/")
async def delete_events():
    return {"deleted": await storage.clear()}
