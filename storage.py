from contextlib import asynccontextmanager
from os import getenv

from beanie import Document, PydanticObjectId, init_beanie
from bson import ObjectId
from pymongo import AsyncMongoClient, IndexModel

from models.events import Event, EventData


class Playtest(Document, EventData):
    class Settings:
        name = "playtests"


class Account(Document):
    email: str
    salt: str
    password_hash: str

    class Settings:
        name = "accounts"
        indexes = [IndexModel("email", unique=True)]


@asynccontextmanager
async def lifespan(app):
    client = AsyncMongoClient(
        getenv("PLAYTEST_MONGO_URI", "mongodb://127.0.0.1:27018"),
        serverSelectionTimeoutMS=5000,
    )
    try:
        database = client[getenv("PLAYTEST_MONGO_DB", "playtest_st")]
        await init_beanie(database=database, document_models=[Playtest, Account])
        yield
    finally:
        await client.close()


def public(document: Playtest) -> Event:
    return Event(id=str(document.id), **document.model_dump(include=set(EventData.model_fields)))


async def create(data: EventData):
    return public(await Playtest(**data.model_dump()).insert())


async def list_all():
    return [public(document) for document in await Playtest.find_all().to_list()]


async def lookup(event_id: str):
    if not ObjectId.is_valid(event_id):
        return None
    return await Playtest.get(PydanticObjectId(event_id))


async def get(event_id: str):
    document = await lookup(event_id)
    return public(document) if document else None


async def update(event_id: str, data: EventData):
    document = await lookup(event_id)
    if document is None:
        return None
    await document.set(data.model_dump())
    return public(document)


async def delete(event_id: str):
    document = await lookup(event_id)
    if document is None:
        return False
    return bool((await document.delete()).deleted_count)


async def clear():
    return (await Playtest.delete_all()).deleted_count
