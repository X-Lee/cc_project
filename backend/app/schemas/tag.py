from pydantic import BaseModel
from typing import Optional


class TagCreate(BaseModel):
    name: str
    color: Optional[str] = "#3B82F6"


class TagUpdate(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None


class TagOut(BaseModel):
    id: int
    name: str
    color: str
    user_id: int
    note_count: int = 0

    model_config = {"from_attributes": True}
