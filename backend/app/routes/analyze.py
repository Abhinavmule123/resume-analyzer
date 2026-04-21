"""POST /analyze — match resume to job description; GET report PDF."""

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app import database
from app.matcher import match_resume_to_job
from app.report_pdf import build_analysis_report_pdf

router = APIRouter()


class AnalyzeBody(BaseModel):
    resume_id: str = Field(..., min_length=1)
    job_description: str = Field(..., min_length=10)
    use_semantic: bool = True


@router.post("/analyze")
async def analyze_match(body: AnalyzeBody):
    if not body.job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty")

    doc = await database.get_resume(body.resume_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")

    raw_text = doc.get("raw_text") or ""
    parsed = doc.get("parsed") or {}
    skills = parsed.get("skills") or []

    try:
        analysis = match_resume_to_job(
            raw_text,
            body.job_description,
            skills,
            use_semantic=body.use_semantic,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    await database.update_resume_analysis(body.resume_id, analysis)

    return {
        "resume_id": body.resume_id,
        "analysis": analysis,
        "parsed_snapshot": parsed,
    }


@router.get("/report/{resume_id}")
async def download_report(resume_id: str):
    doc = await database.get_resume(resume_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")

    parsed = doc.get("parsed") or {}
    analysis = doc.get("last_analysis")
    pdf_bytes = build_analysis_report_pdf(
        doc.get("filename", "resume"),
        parsed,
        analysis,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="resume-report-{resume_id}.pdf"'
        },
    )
