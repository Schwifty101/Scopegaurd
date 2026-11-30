"""PDF text extraction with Tesseract OCR fallback for scanned pages."""
from __future__ import annotations

import io
import logging

import pymupdf

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_bytes: bytes, ocr_char_threshold: int = 50) -> str:
    """Extract text page-by-page; fall back to Tesseract OCR if a page has too few chars."""
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    pages: list[str] = []

    for page_num, page in enumerate(doc):
        text = str(page.get_text("text")).strip()
        if len(text) < ocr_char_threshold:
            ocr_text = _ocr_page(page, page_num)
            if ocr_text:
                text = ocr_text
        if text:
            pages.append(text)

    return "\n\n".join(pages).strip()


def _ocr_page(page: pymupdf.Page, page_num: int) -> str:
    try:
        import pytesseract
        from PIL import Image

        pix = page.get_pixmap(dpi=200)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        return str(pytesseract.image_to_string(img)).strip()
    except Exception as exc:
        logger.warning("OCR skipped on page %d (install tesseract for scanned PDFs): %s", page_num + 1, exc)
        return ""
