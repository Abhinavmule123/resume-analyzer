"""Extract plain text from PDF and DOCX files."""

import io
import re
from typing import BinaryIO

from docx import Document


def extract_text_from_pdf(data: bytes) -> str:
    """Extract text using PyMuPDF (fitz)."""
    import fitz

    doc = fitz.open(stream=data, filetype="pdf")
    parts: list[str] = []
    for page in doc:
        parts.append(page.get_text("text"))
    doc.close()
    return "\n".join(parts)


def extract_text_from_docx(data: bytes) -> str:
    bio = io.BytesIO(data)
    document = Document(bio)
    paragraphs = [p.text for p in document.paragraphs]
    tables: list[str] = []
    for table in document.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells]
            tables.append(" | ".join(cells))
    return "\n".join(paragraphs + tables)


def extract_text(filename: str, data: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return extract_text_from_pdf(data)
    if lower.endswith(".docx"):
        return extract_text_from_docx(data)
    raise ValueError("Unsupported file type. Use PDF or DOCX.")


def normalize_whitespace(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
