import math
import json
import secrets
import re
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import text, desc, asc, func
from app.database import get_db
from app.models.user import User
from app.models.note import Note
from app.models.tag import Tag
from app.models.share import Share
from app.schemas.note import NoteCreate, NoteUpdate, NoteOut, NoteList
from app.dependencies import get_current_user
from app.services.cache_service import cache_service
import io

CACHE_TTL = 300  # 缓存5分钟

router = APIRouter()


def note_to_out(note: Note) -> NoteOut:
    return NoteOut(
        id=note.id,
        title=note.title,
        content=note.content,
        user_id=note.user_id,
        is_favorited=note.is_favorited,
        is_pinned=note.is_pinned,
        is_public=note.is_public,
        share_token=note.share_token,
        created_at=note.created_at,
        updated_at=note.updated_at,
        tags=[{"id": t.id, "name": t.name, "color": t.color} for t in note.tags],
        owner_name=note.owner.username if note.owner else None,
    )


@router.get("", response_model=NoteList)
async def list_notes(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    sort_by: str = Query("updated_at", regex="^(created_at|updated_at|title)$"),
    order: str = Query("desc", regex="^(asc|desc)$"),
    tag_id: Optional[int] = None,
    search: Optional[str] = None,
    favorites_only: bool = False,
    pinned_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 搜索不走缓存（结果变化多）；其他列表查询走缓存
    cache_key = None
    if not search:
        cache_key = f"notes:user:{current_user.id}:p{page}:pp{per_page}:s{sort_by}:o{order}:t{tag_id}:f{favorites_only}:pin{pinned_only}"
        cached = await cache_service.get_json(cache_key)
        if cached:
            return NoteList(**cached)

    query = db.query(Note).options(joinedload(Note.tags), joinedload(Note.owner)).filter(
        Note.user_id == current_user.id
    )

    if favorites_only:
        query = query.filter(Note.is_favorited == True)
    if pinned_only:
        query = query.filter(Note.is_pinned == True)
    if tag_id:
        query = query.filter(Note.tags.any(Tag.id == tag_id))
    if search:
        fts_result = db.execute(
            text("SELECT rowid FROM notes_fts WHERE notes_fts MATCH :query"),
            {"query": search},
        )
        matching_ids = [row[0] for row in fts_result]
        if not matching_ids:
            return NoteList(items=[], total=0, page=page, per_page=per_page, pages=0)
        query = query.filter(Note.id.in_(matching_ids))

    total = query.count()
    order_func = desc if order == "desc" else asc
    query = query.order_by(Note.is_pinned.desc(), order_func(getattr(Note, sort_by)))
    notes = query.offset((page - 1) * per_page).limit(per_page).all()

    result = NoteList(
        items=[note_to_out(n) for n in notes],
        total=total,
        page=page,
        per_page=per_page,
        pages=math.ceil(total / per_page) if total > 0 else 0,
    )

    if cache_key:
        await cache_service.set_json(cache_key, result.model_dump(), ttl=CACHE_TTL)

    return result


@router.get("/count")
async def get_notes_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total = db.query(func.count(Note.id)).filter(Note.user_id == current_user.id).scalar()
    favorites = db.query(func.count(Note.id)).filter(
        Note.user_id == current_user.id, Note.is_favorited == True
    ).scalar()
    pinned = db.query(func.count(Note.id)).filter(
        Note.user_id == current_user.id, Note.is_pinned == True
    ).scalar()
    shared = db.query(func.count(Share.id)).filter(
        Share.shared_with_id == current_user.id
    ).scalar()
    return {"total": total, "favorites": favorites, "pinned": pinned, "shared": shared}


@router.post("", response_model=NoteOut, status_code=201)
async def create_note(
    data: NoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = Note(title=data.title, content=data.content, user_id=current_user.id)
    if data.tag_ids:
        tags = db.query(Tag).filter(Tag.id.in_(data.tag_ids), Tag.user_id == current_user.id).all()
        note.tags = tags
    db.add(note)
    db.commit()
    db.refresh(note)
    await cache_service.clear_pattern(f"notes:user:{current_user.id}:*")
    return note_to_out(note)


@router.get("/shared-with-me", response_model=NoteList)
def list_shared_with_me(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        db.query(Note)
        .join(Share, Share.note_id == Note.id)
        .options(joinedload(Note.tags), joinedload(Note.owner))
        .filter(Share.shared_with_id == current_user.id)
    )
    total = query.count()
    notes = query.order_by(desc(Note.updated_at)).offset((page - 1) * per_page).limit(per_page).all()
    return NoteList(
        items=[note_to_out(n) for n in notes],
        total=total,
        page=page,
        per_page=per_page,
        pages=math.ceil(total / per_page) if total > 0 else 0,
    )


@router.get("/public/{share_token}", response_model=NoteOut)
def get_public_note(share_token: str, db: Session = Depends(get_db)):
    note = (
        db.query(Note)
        .options(joinedload(Note.tags), joinedload(Note.owner))
        .filter(Note.share_token == share_token, Note.is_public == True)
        .first()
    )
    if not note:
        raise HTTPException(status_code=404, detail="Note not found or not public")
    return note_to_out(note)


@router.get("/{note_id}", response_model=NoteOut)
async def get_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 尝试从缓存读取
    cache_key = f"note:{note_id}"
    cached = await cache_service.get_json(cache_key)
    if cached:
        cached_note = NoteOut(**cached)
        if cached_note.user_id != current_user.id:
            share = (
                db.query(Share)
                .filter(Share.note_id == note_id, Share.shared_with_id == current_user.id)
                .first()
            )
            if not share:
                raise HTTPException(status_code=403, detail="Access denied")
        return cached_note

    note = (
        db.query(Note)
        .options(joinedload(Note.tags), joinedload(Note.owner))
        .filter(Note.id == note_id)
        .first()
    )
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    if note.user_id != current_user.id:
        share = (
            db.query(Share)
            .filter(Share.note_id == note_id, Share.shared_with_id == current_user.id)
            .first()
        )
        if not share:
            raise HTTPException(status_code=403, detail="Access denied")

    result = note_to_out(note)
    await cache_service.set_json(cache_key, result.model_dump(), ttl=CACHE_TTL)
    return result


@router.put("/{note_id}", response_model=NoteOut)
async def update_note(
    note_id: int,
    data: NoteUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    has_write = note.user_id == current_user.id
    if not has_write:
        share = (
            db.query(Share)
            .filter(
                Share.note_id == note_id,
                Share.shared_with_id == current_user.id,
                Share.permission == "write",
            )
            .first()
        )
        if not share:
            raise HTTPException(status_code=403, detail="Access denied")

    if data.title is not None:
        note.title = data.title
    if data.content is not None:
        note.content = data.content
    if data.tag_ids is not None and note.user_id == current_user.id:
        tags = db.query(Tag).filter(Tag.id.in_(data.tag_ids), Tag.user_id == current_user.id).all()
        note.tags = tags
    db.commit()
    db.refresh(note)
    await cache_service.delete(f"note:{note_id}")
    await cache_service.clear_pattern(f"notes:user:{note.user_id}:*")
    return note_to_out(note)


@router.delete("/{note_id}", status_code=204)
async def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
    await cache_service.delete(f"note:{note_id}")
    await cache_service.clear_pattern(f"notes:user:{current_user.id}:*")


@router.patch("/{note_id}/favorite", response_model=NoteOut)
async def toggle_favorite(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).options(joinedload(Note.tags), joinedload(Note.owner)).filter(
        Note.id == note_id, Note.user_id == current_user.id
    ).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.is_favorited = not note.is_favorited
    db.commit()
    db.refresh(note)
    await cache_service.delete(f"note:{note_id}")
    await cache_service.clear_pattern(f"notes:user:{current_user.id}:*")
    return note_to_out(note)


@router.patch("/{note_id}/pin", response_model=NoteOut)
async def toggle_pin(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).options(joinedload(Note.tags), joinedload(Note.owner)).filter(
        Note.id == note_id, Note.user_id == current_user.id
    ).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.is_pinned = not note.is_pinned
    db.commit()
    db.refresh(note)
    await cache_service.delete(f"note:{note_id}")
    await cache_service.clear_pattern(f"notes:user:{current_user.id}:*")
    return note_to_out(note)


@router.get("/{note_id}/export")
def export_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    content = f"# {note.title}\n\n{note.content}"
    buffer = io.BytesIO(content.encode("utf-8"))
    filename = f"{note.title}.md"
    return StreamingResponse(
        buffer,
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/import", response_model=NoteOut, status_code=201)
async def import_md_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.filename or not file.filename.lower().endswith(".md"):
        raise HTTPException(status_code=422, detail="Only .md files are supported")
    content_bytes = await file.read()
    if len(content_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large (max 10MB)")
    content = content_bytes.decode("utf-8", errors="replace")

    # 从内容中提取标题：优先用第一个 # 标题，否则用文件名
    title = file.filename.rsplit(".", 1)[0]
    lines = content.split("\n")
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# "):
            title = stripped[2:].strip()
            # 去掉标题行本身，避免重复
            idx = lines.index(line)
            content = "\n".join(lines[:idx] + lines[idx + 1:]).strip()
            break

    note = Note(title=title, content=content, user_id=current_user.id)
    db.add(note)
    db.commit()
    db.refresh(note)
    await cache_service.clear_pattern(f"notes:user:{current_user.id}:*")
    return note_to_out(note)
