"""Generate a simple PDF report for an analyzed resume."""

import io
from datetime import datetime
from typing import Any, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_analysis_report_pdf(
    filename: str,
    parsed: dict[str, Any],
    analysis: Optional[dict[str, Any]],
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=inch * 0.75,
        leftMargin=inch * 0.75,
        topMargin=inch * 0.75,
        bottomMargin=inch * 0.75,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=12,
        textColor=colors.HexColor("#1e3a5f"),
    )
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, spaceAfter=6)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14)

    story: list = []
    story.append(Paragraph("Resume Analysis Report", title_style))
    story.append(
        Paragraph(
            f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')} &nbsp;|&nbsp; File: {filename}",
            body,
        )
    )
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Contact &amp; Summary", h2))
    for label, key in [
        ("Name", "name"),
        ("Email", "email"),
        ("Phone", "phone"),
    ]:
        val = parsed.get(key) or "—"
        story.append(Paragraph(f"<b>{label}:</b> {val}", body))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Skills", h2))
    skills = parsed.get("skills") or []
    story.append(Paragraph(", ".join(skills) if skills else "—", body))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Education", h2))
    for line in (parsed.get("education") or [])[:10]:
        story.append(Paragraph(f"• {line}", body))
    if not parsed.get("education"):
        story.append(Paragraph("—", body))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Experience highlights", h2))
    for line in (parsed.get("experience") or [])[:12]:
        story.append(Paragraph(f"• {line}", body))
    if not parsed.get("experience"):
        story.append(Paragraph("—", body))

    if analysis:
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph("Job match analysis", h2))
        story.append(
            Paragraph(
                f"<b>Match score:</b> {analysis.get('match_score', 'N/A')}%",
                body,
            )
        )
        ms = analysis.get("missing_skills") or []
        if ms:
            story.append(Paragraph("<b>Skills to add:</b>", body))
            story.append(Paragraph(", ".join(ms[:20]), body))
        recs = analysis.get("recommendations") or []
        if recs:
            story.append(Spacer(1, 0.1 * inch))
            story.append(Paragraph("<b>Recommendations</b>", body))
            for r in recs[:8]:
                story.append(Paragraph(f"• {r}", body))

        kd = analysis.get("job_keyword_density") or []
        if kd:
            data = [["Term", "Count", "% of JD tokens"]] + [
                [row["term"], str(row["count"]), f"{row['density']}%"] for row in kd[:12]
            ]
            t = Table(data, colWidths=[2 * inch, inch, 1.5 * inch])
            t.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                        ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ]
                )
            )
            story.append(Spacer(1, 0.1 * inch))
            story.append(Paragraph("<b>Job description keyword density (sample)</b>", body))
            story.append(t)

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
