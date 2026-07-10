import fitz
import pdfplumber
from typing import List


def parse_pdf_to_pages(path: str) -> List[str]:
    # Try PyMuPDF (fitz) first
    try:
        doc = fitz.open(path)
        pages = []
        for p in doc:
            text = p.get_text("text")
            pages.append(clean_text(text))
        if any(pages):
            return pages
    except Exception:
        pass

    # Fallback to pdfplumber
    try:
        pages = []
        with pdfplumber.open(path) as pdf:
            for p in pdf.pages:
                text = p.extract_text() or ""
                pages.append(clean_text(text))
        return pages
    except Exception:
        return []


def clean_text(t: str) -> str:
    if not t:
        return ""
    # basic cleaning
    return "\n".join([line.strip() for line in t.splitlines() if line.strip()])
