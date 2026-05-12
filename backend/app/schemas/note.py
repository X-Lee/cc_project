from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class TagBrief(BaseModel):
    id: int
    name: str
    color: str

    model_config = {"from_attributes": True}


class NoteCreate(BaseModel):
    title: str
    content: str = ""
    tag_ids: Optional[List[int]] = None


class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    tag_ids: Optional[List[int]] = None


class NoteOut(BaseModel):
    id: int
    title: str
    content: str
    user_id: int
    is_favorited: bool
    is_pinned: bool
    is_public: bool
    share_token: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    tags: List[TagBrief] = []
    owner_name: Optional[str] = None

    model_config = {"from_attributes": True}


class NoteList(BaseModel):
    items: List[NoteOut]
    total: int
    page: int
    per_page: int
    pages: int
