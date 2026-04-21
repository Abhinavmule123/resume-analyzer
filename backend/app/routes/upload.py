"""POST /upload — upload and parse resume."""

from fastapi import APIRouter, File, HTTPException, UploadFile

from app import database
from app.nlp import parse_resume_structured
from app.parser import extract_text, normalize_whitespace

router = APIRouter()


@router.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename")

    lower = file.filename.lower()
    if not (lower.endswith(".pdf") or lower.endswith(".docx")):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Upload a PDF or DOCX file.",
        )

    raw = await file.read()
    if len(raw) == 0:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(raw) > 15 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 15MB)")

    try:
        text = normalize_whitespace(extract_text(file.filename, raw))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not parse file: {e!s}") from e

    if len(text.strip()) < 20:
        raise HTTPException(
            status_code=422,
            detail="Could not extract enough text from this document.",
        )

    parsed = parse_resume_structured(text)

    doc = {
        "filename": file.filename,
        "raw_text": text[:50000],
        "parsed": parsed,
        "last_analysis": None,
    }
    resume_id = await database.insert_resume(doc)

    return {
        "resume_id": resume_id,
        "filename": file.filename,
        "parsed": parsed,
    }
