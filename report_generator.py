"""
report_generator.py
-------------------
Builds the "FINAL JOB ASSISTANT REPORT" PDF.

The layout and sections are the same as notebook Step 11.5. The differences:
    * The PDF is built in memory and returned as bytes (so Streamlit's
      download button can serve it) instead of being saved to a file.
    * Text is passed through `_safe()` so characters that the built-in PDF
      font cannot draw do not appear as black boxes.
"""

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


def _safe(text):
    """Escape XML characters and replace characters the PDF font cannot draw."""
    text = str(text)
    text = text.encode("cp1252", errors="replace").decode("cp1252")
    return escape(text)


def generate_pdf_report(resume_profile, job_match, skill_gap):
    """Create the final report and return it as PDF bytes.

    Parameters are the three agent outputs:
        resume_profile : ResumeProfile
        job_match      : JobMatchResult
        skill_gap      : SkillGapResult
    """
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=18,
        spaceAfter=20
    )

    heading_style = styles["Heading2"]
    normal_style = styles["BodyText"]

    story = []

    # Report Title
    story.append(Paragraph(
        "FINAL JOB ASSISTANT REPORT",
        title_style
    ))

    story.append(HRFlowable(width="100%", color=colors.grey))
    story.append(Spacer(1, 15))

    # Candidate Information
    story.append(Paragraph("1. Candidate Information", heading_style))

    story.append(Paragraph(
        f"Name: {_safe(resume_profile.name)}",
        normal_style
    ))

    for education in resume_profile.education:
        story.append(Paragraph(
            f"Education: {_safe(education)}",
            normal_style
        ))

    story.append(Spacer(1, 12))

    # Job Information
    story.append(Paragraph("2. Job Information", heading_style))

    story.append(Paragraph(
        f"Company: {_safe(job_match.company)}",
        normal_style
    ))

    story.append(Paragraph(
        f"Role: {_safe(job_match.role)}",
        normal_style
    ))

    story.append(Paragraph(
        f"Match Score: {_safe(job_match.match_score)}%",
        normal_style
    ))

    story.append(Spacer(1, 12))

    # Matched Skills
    story.append(Paragraph("3. Matched Skills", heading_style))

    for item in job_match.matched_skills:
        story.append(Paragraph(
            f"- {_safe(item.skill)}",
            normal_style
        ))

    story.append(Spacer(1, 12))

    # Related Skills
    story.append(Paragraph("4. Related Skills", heading_style))

    for item in job_match.related_skills:
        story.append(Paragraph(
            f"- {_safe(item.skill)}",
            normal_style
        ))

    story.append(Spacer(1, 12))

    # Missing Skills
    story.append(Paragraph("5. Missing Skills", heading_style))

    for skill in job_match.missing_skills:
        story.append(Paragraph(
            f"- {_safe(skill)}",
            normal_style
        ))

    story.append(Spacer(1, 12))

    # Skill Gap Recommendations
    story.append(Paragraph(
        "6. Skill Gap Recommendations",
        heading_style
    ))

    for item in skill_gap.missing_skills:

        story.append(Paragraph(
            f"Skill: {_safe(item.skill)}",
            styles["Heading3"]
        ))

        story.append(Paragraph(
            f"Importance: {_safe(item.importance)}",
            normal_style
        ))

        story.append(Paragraph(
            "Topics to Learn:",
            normal_style
        ))

        for topic in item.topics_to_learn:
            story.append(Paragraph(
                f"- {_safe(topic)}",
                normal_style
            ))

        story.append(Paragraph(
            "Practical Tasks:",
            normal_style
        ))

        for task in item.practical_tasks:
            story.append(Paragraph(
                f"- {_safe(task)}",
                normal_style
            ))

        story.append(Spacer(1, 10))

    # Generate PDF
    doc.build(story)

    return buffer.getvalue()
