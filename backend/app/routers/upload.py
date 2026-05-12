from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from app.config import settings
from app.models.user import User
from app.dependencies import get_current_user
from app.utils.file_utils import validate_image, generate_unique_filename

router = APIRouter()

upload_dir = Path(settings.UPLOAD_DIR)
upload_dir.mkdir(parents=True, exist_ok=True)


@router.post("/upload/image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    if not validate_image(content, file.filename):
        raise HTTPException(status_code=422, detail="Invalid image file")
    filename = generate_unique_filename(file.filename)
    file_path = upload_dir / filename
    with open(file_path, "wb") as f:
        f.write(content)
    return {"url": f"/api/uploads/{filename}", "filename": filename}


@router.get("/uploads/{filename}")
async def serve_file(filename: str):
    file_path = upload_dir / filename
    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    return FileResponse(file_path)
