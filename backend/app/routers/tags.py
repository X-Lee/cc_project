from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.user import User
from app.models.tag import Tag
from app.models.note_tag import note_tags
from app.schemas.tag import TagCreate, TagUpdate, TagOut
from app.dependencies import get_current_user

router = APIRouter()


def tag_with_count(tag: Tag, count: int) -> TagOut:
    return TagOut(
        id=tag.id,
        name=tag.name,
        color=tag.color,
        user_id=tag.user_id,
        note_count=count,
    )


@router.get("", response_model=list[TagOut])
def list_tags(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    results = (
        db.query(Tag, func.count(note_tags.c.note_id))
        .outerjoin(note_tags, note_tags.c.tag_id == Tag.id)
        .filter(Tag.user_id == current_user.id)
        .group_by(Tag.id)
        .order_by(Tag.name)
        .all()
    )
    return [tag_with_count(tag, count) for tag, count in results]


@router.post("", response_model=TagOut, status_code=201)
def create_tag(
    data: TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(Tag).filter(
        Tag.name == data.name, Tag.user_id == current_user.id
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Tag already exists")
    tag = Tag(name=data.name, color=data.color, user_id=current_user.id)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag_with_count(tag, 0)


@router.put("/{tag_id}", response_model=TagOut)
def update_tag(
    tag_id: int,
    data: TagUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = db.query(Tag).filter(Tag.id == tag_id, Tag.user_id == current_user.id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    if data.name is not None:
        existing = db.query(Tag).filter(
            Tag.name == data.name, Tag.user_id == current_user.id, Tag.id != tag_id
        ).first()
        if existing:
            raise HTTPException(status_code=409, detail="Tag name already exists")
        tag.name = data.name
    if data.color is not None:
        tag.color = data.color
    db.commit()
    db.refresh(tag)
    count = db.query(func.count(note_tags.c.note_id)).filter(note_tags.c.tag_id == tag.id).scalar()
    return tag_with_count(tag, count)


@router.delete("/{tag_id}", status_code=204)
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = db.query(Tag).filter(Tag.id == tag_id, Tag.user_id == current_user.id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    db.delete(tag)
    db.commit()
