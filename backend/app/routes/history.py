"""GET /history — list past uploads and analyses."""

from fastapi import APIRouter, HTTPException

from app import database

router = APIRouter()


def _sanitize(doc: dict) -> dict:
    """Omit large raw text from list view."""
    out = dict(doc)
    out.pop("raw_text", None)
    if "parsed" in out and isinstance(out["parsed"], dict):
        p = dict(out["parsed"])
        if "cleaned_text_preview" in p:
            p["cleaned_text_preview"] = (p.get("cleaned_text_preview") or "")[:500]
        out["parsed"] = p
    return out


@router.get("/history")
async def history(limit: int = 30):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="limit must be 1–100")
    items = await database.list_resumes(limit=limit)
    return {"items": [_sanitize(d) for d in items]}


@router.get("/resume/{resume_id}")
async def get_one(resume_id: str):
    doc = await database.get_resume(resume_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")
    out = dict(doc)
    rt = out.get("raw_text") or ""
    out["raw_text"] = rt[:8000] + ("..." if len(rt) > 8000 else "")
    return out
