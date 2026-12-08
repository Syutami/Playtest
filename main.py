from fastapi import FastAPI

from routes.events import router as events
from routes.pages import router as pages
from routes.users import router as users
from storage import lifespan

app = FastAPI(title="Playtest — планировщик плейтестов", lifespan=lifespan)
app.include_router(users)
app.include_router(events)
app.include_router(pages)
