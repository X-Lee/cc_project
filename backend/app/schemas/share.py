from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ShareCreate(BaseModel):
    note_id: int
    shared_with_username: str
    permission: str = "read"


class ShareOut(BaseModel):
    id: int
    note_id: int
    owner_id: int
    shared_with_id: Optional[int] = None
    shared_with_username: Optional[str] = None
    permission: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ShareLinkOut(BaseModel):
    share_token: str
    url: str
