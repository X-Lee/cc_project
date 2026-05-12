from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Share(Base):
    __tablename__ = "shares"
    __table_args__ = (
        UniqueConstraint("note_id", "shared_with_id", name="uq_share_note_user"),
    )

    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(Integer, ForeignKey("notes.id", ondelete="CASCADE"),
                     nullable=False, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    shared_with_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                            nullable=True)
    permission = Column(String(10), default="read")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    note = relationship("Note", back_populates="shares")
    owner = relationship("User", foreign_keys=[owner_id], back_populates="shared_notes_given")
    shared_with = relationship("User", foreign_keys=[shared_with_id],
                               back_populates="shared_notes_received")
