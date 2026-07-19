from datetime import datetime
from pydantic import BaseModel, Field


class CollectionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)


class CollectionData(BaseModel):
    id: str
    name: str
    description: str | None = None
    created_at: datetime
