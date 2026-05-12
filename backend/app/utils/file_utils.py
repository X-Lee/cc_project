import uuid
from pathlib import Path
from PIL import Image
import io

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB


def validate_image(content: bytes, filename: str) -> bool:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False
    if len(content) > MAX_IMAGE_SIZE:
        return False
    if ext != ".svg":
        try:
            Image.open(io.BytesIO(content)).verify()
        except Exception:
            return False
    return True


def generate_unique_filename(original_filename: str) -> str:
    ext = Path(original_filename).suffix.lower()
    return f"{uuid.uuid4().hex}{ext}"
