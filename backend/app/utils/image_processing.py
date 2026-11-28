"""
LeafDoc – Image Processing Utilities
Handles image validation, preprocessing, and thumbnail generation.
"""

import io
import uuid
import logging
from pathlib import Path
from typing import Tuple, Optional

import cv2
import numpy as np
from PIL import Image, ExifTags

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_SIZE_MB   = 5
MODEL_INPUT_SIZE   = 224


# ── Validate ──────────────────────────────────────────────────────────────────
def validate_image(
    file_bytes: bytes,
    filename:   str,
    max_mb:     int = MAX_FILE_SIZE_MB,
) -> Tuple[bool, str]:
    """
    Validate image file — extension, size, and MIME type.
    Returns (is_valid, error_message).
    """
    # Extension check
    ext = Path(filename).suffix.lstrip(".").lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Invalid file type '{ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"

    # Size check
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > max_mb:
        return False, f"File too large ({size_mb:.1f} MB). Maximum: {max_mb} MB"

    # MIME / magic bytes check
    if not _is_valid_image_bytes(file_bytes):
        return False, "File does not appear to be a valid image."

    return True, ""


def _is_valid_image_bytes(file_bytes: bytes) -> bool:
    """Check image magic bytes to verify it's a real image."""
    try:
        img = Image.open(io.BytesIO(file_bytes))
        img.verify()
        return True
    except Exception:
        return False


# ── Preprocess ────────────────────────────────────────────────────────────────
def preprocess_for_model(
    file_bytes: bytes,
    target_size: int = MODEL_INPUT_SIZE,
) -> np.ndarray:
    """
    Preprocess image for CNN inference.
    Steps: Strip EXIF → Resize → RGB → Normalize [0,1] → Add batch dim
    Returns shape: (1, target_size, target_size, 3)
    """
    # Strip EXIF and normalize orientation
    pil_img = _strip_exif(file_bytes)

    # Resize
    pil_img = pil_img.convert("RGB").resize(
        (target_size, target_size), Image.LANCZOS
    )

    # To numpy
    img_array = np.array(pil_img, dtype=np.float32)

    # Normalize [0, 1]
    img_array /= 255.0

    # Add batch dimension → (1, H, W, 3)
    return np.expand_dims(img_array, axis=0)


def _strip_exif(file_bytes: bytes) -> Image.Image:
    """
    Remove EXIF metadata and correct orientation from image.
    Prevents orientation issues with mobile phone photos.
    """
    try:
        img = Image.open(io.BytesIO(file_bytes))

        # Correct orientation
        exif = img._getexif()  # type: ignore
        if exif:
            orientation_key = next(
                (k for k, v in ExifTags.TAGS.items() if v == "Orientation"), None
            )
            if orientation_key and orientation_key in exif:
                orientation = exif[orientation_key]
                rotations = {3: 180, 6: 270, 8: 90}
                if orientation in rotations:
                    img = img.rotate(rotations[orientation], expand=True)

        # Strip EXIF — recreate image without metadata
        clean = Image.new(img.mode, img.size)
        clean.putdata(list(img.getdata()))
        return clean

    except Exception:
        # Fallback: return image as-is
        return Image.open(io.BytesIO(file_bytes))


# ── Thumbnail ─────────────────────────────────────────────────────────────────
def generate_thumbnail(
    file_bytes:  bytes,
    output_path: Path,
    size:        Tuple[int, int] = (256, 256),
) -> Optional[str]:
    """
    Generate a small thumbnail for prediction history display.
    Returns thumbnail filename or None if failed.
    """
    try:
        img      = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        img.thumbnail(size, Image.LANCZOS)
        thumb_name = f"thumb_{uuid.uuid4().hex}.jpg"
        thumb_path = output_path / thumb_name
        img.save(str(thumb_path), "JPEG", quality=85, optimize=True)
        return thumb_name
    except Exception as e:
        logger.warning(f"Thumbnail generation failed: {e}")
        return None


# ── Image info ────────────────────────────────────────────────────────────────
def get_image_info(file_bytes: bytes) -> dict:
    """Return basic image metadata: dimensions, format, size."""
    try:
        img = Image.open(io.BytesIO(file_bytes))
        return {
            "width":   img.width,
            "height":  img.height,
            "format":  img.format,
            "mode":    img.mode,
            "size_kb": round(len(file_bytes) / 1024, 1),
        }
    except Exception:
        return {}


# ── Save uploaded file ────────────────────────────────────────────────────────
def save_upload(
    file_bytes: bytes,
    upload_dir: Path,
    original_ext: str,
) -> str:
    """
    Save uploaded image with a UUID filename.
    Returns the saved filename.
    """
    filename  = f"{uuid.uuid4().hex}.{original_ext.lower().lstrip('.')}"
    file_path = upload_dir / filename
    upload_dir.mkdir(parents=True, exist_ok=True)

    with open(file_path, "wb") as f:
        f.write(file_bytes)

    logger.debug(f"Saved upload: {file_path}")
    return filename
