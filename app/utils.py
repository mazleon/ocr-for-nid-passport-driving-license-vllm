"""Utility functions for the OCR API."""
import logging
import sys
from pathlib import Path
from typing import Set
import uuid
import hashlib
from logging.handlers import RotatingFileHandler
from fastapi import UploadFile
import aiofiles

from app.config import get_settings

settings = get_settings()


def setup_logging():
    """Configure application logging with file rotation."""
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Create logs directory
    log_dir = Path(settings.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Configure handlers
    handlers = [
        logging.StreamHandler(sys.stdout),
        RotatingFileHandler(
            log_dir / settings.log_file,
            maxBytes=settings.log_max_bytes,
            backupCount=settings.log_backup_count,
            encoding='utf-8'
        )
    ]
    
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format=log_format,
        handlers=handlers
    )
    
    # Reduce noise from transformers library
    logging.getLogger("transformers").setLevel(logging.WARNING)
    logging.getLogger("torch").setLevel(logging.WARNING)
    logging.getLogger("PIL").setLevel(logging.WARNING)


def validate_image_file(
    file: UploadFile, 
    max_size: int, 
    allowed_extensions: Set[str]
) -> None:
    """
    Validate uploaded image file.
    
    Args:
        file: Uploaded file
        max_size: Maximum file size in bytes
        allowed_extensions: Set of allowed file extensions
        
    Raises:
        ValueError: If validation fails
    """
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in allowed_extensions:
        raise ValueError(
            f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    # Check content type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise ValueError("File must be an image")
    
    # Note: File size check is done during upload by FastAPI
    # This is a secondary check if needed
    if hasattr(file, 'size') and file.size and file.size > max_size:
        raise ValueError(
            f"File too large. Maximum size: {max_size / 1024 / 1024}MB"
        )


async def save_upload_file(file: UploadFile, upload_dir: str) -> Path:
    """
    Save uploaded file to temporary directory.
    
    Args:
        file: Uploaded file
        upload_dir: Directory to save file
        
    Returns:
        Path to saved file
    """
    # Generate unique filename
    file_ext = Path(file.filename).suffix.lower()
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = Path(upload_dir) / unique_filename
    
    # Ensure directory exists
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Save file asynchronously
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await file.read()
        await out_file.write(content)
    
    return file_path


def compute_file_hash(file_path: Path) -> str:
    """Compute SHA256 hash of a file for caching."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()
