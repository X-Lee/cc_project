import secrets
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.note import Note
from app.models.share import Share
from app.schemas.share import ShareCreate, ShareOut, ShareLinkOut
from app.dependencies import get_current_user

router = APIRouter()


@router.post("", response_model=ShareOut, status_code=201)
def share_note(
    data: ShareCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == data.note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found or not owned by you")
    target_user = db.query(User).filter(User.username == data.shared_with_username).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    if target_user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot share with yourself")
    existing = db.query(Share).filter(
        Share.note_id == data.note_id, Share.shared_with_id == target_user.id
    ).first()
    if existing:
        existing.permission = data.permission
        db.commit()
        db.refresh(existing)
        return ShareOut(
            id=existing.id,
            note_id=existing.note_id,
            owner_id=existing.owner_id,
            shared_with_id=existing.shared_with_id,
            shared_with_username=target_user.username,
            permission=existing.permission,
            created_at=existing.created_at,
        )
    share = Share(
        note_id=data.note_id,
        owner_id=current_user.id,
        shared_with_id=target_user.id,
        permission=data.permission,
    )
    db.add(share)
    db.commit()
    db.refresh(share)
    return ShareOut(
        id=share.id,
        note_id=share.note_id,
        owner_id=share.owner_id,
        shared_with_id=share.shared_with_id,
        shared_with_username=target_user.username,
        permission=share.permission,
        created_at=share.created_at,
    )


@router.get("/note/{note_id}", response_model=list[ShareOut])
def list_shares(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    shares = db.query(Share).filter(Share.note_id == note_id).all()
    result = []
    for s in shares:
        username = None
        if s.shared_with_id:
            u = db.query(User).filter(User.id == s.shared_with_id).first()
            username = u.username if u else None
        result.append(ShareOut(
            id=s.id,
            note_id=s.note_id,
            owner_id=s.owner_id,
            shared_with_id=s.shared_with_id,
            shared_with_username=username,
            permission=s.permission,
            created_at=s.created_at,
        ))
    return result


@router.delete("/{share_id}", status_code=204)
def revoke_share(
    share_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    share = db.query(Share).filter(Share.id == share_id, Share.owner_id == current_user.id).first()
    if not share:
        raise HTTPException(status_code=404, detail="Share not found")
    db.delete(share)
    db.commit()


@router.post("/link/{note_id}", response_model=ShareLinkOut)
def generate_share_link(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    if not note.share_token:
        note.share_token = secrets.token_urlsafe(32)
    note.is_public = True
    db.commit()
    db.refresh(note)
    return ShareLinkOut(
        share_token=note.share_token,
        url=f"/shared/{note.share_token}",
    )


@router.delete("/link/{note_id}", status_code=204)
def revoke_share_link(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.is_public = False
    note.share_token = None
    db.commit()
