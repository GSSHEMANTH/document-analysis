import io
import os
import fitz
import logging
from PIL import Image
from typing import List, Tuple

logger = logging.getLogger(__name__)

def get_mime_type(filename: str) -> str:
    """Helper to determine MIME type based on file extension."""
    ext = os.path.splitext(filename)[1].lower()
    if ext == '.pdf':
        return 'application/pdf'
    elif ext in ['.png']:
        return 'image/png'
    elif ext in ['.jpg', '.jpeg']:
        return 'image/jpeg'
    else:
        return 'application/octet-stream'

def detect_pdf_text_density(file_bytes: bytes) -> Tuple[int, bool]:
    """
    Opens a PDF and counts the number of selectable characters.
    Returns:
        Tuple of (character_count, is_scanned_pdf)
    """
    char_count = 0
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            char_count += len(page.get_text().strip())
        doc.close()
    except Exception as e:
        logger.error(f"Error reading PDF for text density: {e}")
        return 0, True

    # If character count is extremely low (e.g. < 20 characters per page average),
    # classify it as a scanned/low-quality PDF
    is_scanned = char_count < 50
    return char_count, is_scanned

def convert_pdf_to_images(file_bytes: bytes, dpi: int = 150) -> List[bytes]:
    """
    Converts PDF pages into image bytes (PNG format) using PyMuPDF.
    This does not require external poppler dependencies on Windows.
    """
    image_list = []
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for i in range(len(doc)):
            page = doc.load_page(i)
            pix = page.get_pixmap(dpi=dpi)
            img_bytes = pix.tobytes("png")
            image_list.append(img_bytes)
        doc.close()
    except Exception as e:
        logger.error(f"Error converting PDF to images: {e}")
    return image_list

def resize_or_compress_image(image_bytes: bytes, max_size: int = 1600) -> bytes:
    """
    Resizes the image if it exceeds max_size width/height,
    and returns compressed JPEG bytes. Useful for low-quality simulations.
    """
    try:
        img = Image.open(io.BytesIO(image_bytes))
        # Keep aspect ratio
        img.thumbnail((max_size, max_size))
        output = io.BytesIO()
        # Save as JPEG with good quality
        img_format = img.format if img.format in ['PNG', 'JPEG'] else 'JPEG'
        img.save(output, format=img_format, quality=85)
        return output.getvalue()
    except Exception as e:
        logger.error(f"Error compressing image: {e}")
        return image_bytes
