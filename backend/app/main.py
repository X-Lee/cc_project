from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine, init_fts
from app.models import User, Note, Tag, note_tags, Share
from app.routers import auth, notes, tags, shares, upload
from app.services.cache_service import cache_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    init_fts()
    await cache_service.connect()
    yield
    await cache_service.disconnect()


app = FastAPI(title="Markdown Notes API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost", "http://localhost:80"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(notes.router, prefix="/api/notes", tags=["notes"])
app.include_router(tags.router, prefix="/api/tags", tags=["tags"])
app.include_router(shares.router, prefix="/api/shares", tags=["shares"])
app.include_router(upload.router, prefix="/api", tags=["upload"])
