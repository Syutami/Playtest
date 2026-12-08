from pydantic import BaseModel, Field


class EventData(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    game: str = Field(min_length=1, max_length=120)
    build: str = Field(min_length=1, max_length=40)
    description: str = Field(min_length=1)
    location: str = Field(min_length=1)
    image: str = ""
    tags: list[str] = Field(default_factory=list)


class Event(EventData):
    id: str
