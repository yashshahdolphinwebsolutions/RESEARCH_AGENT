import os
import tempfile
from datetime import datetime
from app.models.research_session import ResearchSession
from app.models.generated_question import GeneratedQuestion


class ExportService:
    """
    Generates PDF and DOCX questionnaire documents from a research session.
    """

    # ── PDF ───────────────────────────────────────────────────────────────────

    def export_pdf(self, session: ResearchSession) -> str:
        """Generate a styled PDF and return the file path."""
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
        )

        tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
        tmp_path = tmp.name
        tmp.close()

        doc = SimpleDocTemplate(
            tmp_path,
            pagesize=A4,
            leftMargin=2 * cm,
            rightMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "Title", parent=styles["Title"],
            fontSize=20, textColor=colors.HexColor("#1a1a2e"), spaceAfter=6,
        )
        heading_style = ParagraphStyle(
            "Heading", parent=styles["Heading2"],
            fontSize=13, textColor=colors.HexColor("#4361ee"), spaceBefore=12, spaceAfter=4,
        )
        body_style = ParagraphStyle(
            "Body", parent=styles["Normal"],
            fontSize=10, leading=14,
        )

        questions = (
            GeneratedQuestion.query
            .filter_by(research_session_id=session.id)
            .order_by(GeneratedQuestion.order_index)
            .all()
        )

        story = []
        story.append(Paragraph("Research Agent — Requirements Questionnaire", title_style))
        story.append(Paragraph(f"Session #{session.id} | {session.document_name}", body_style))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", body_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#4361ee")))
        story.append(Spacer(1, 0.4 * cm))

        # Group by category
        categories: dict[str, list] = {}
        for q in questions:
            categories.setdefault(q.category, []).append(q)

        for category, qs in categories.items():
            story.append(Paragraph(f"📌 {category.title()} Requirements", heading_style))
            for idx, q in enumerate(qs, 1):
                story.append(Paragraph(f"Q{idx}. {q.question}", body_style))
                answer_text = q.answer if q.answer else "_" * 60
                story.append(Paragraph(f"Answer: {answer_text}", body_style))
                story.append(Spacer(1, 0.2 * cm))

        doc.build(story)
        return tmp_path

    # ── DOCX ──────────────────────────────────────────────────────────────────

    def export_docx(self, session: ResearchSession) -> str:
        """Generate a structured DOCX and return the file path."""
        from docx import Document
        from docx.shared import Pt, RGBColor, Cm
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        doc = Document()
        # Title
        title = doc.add_heading("Research Agent — Requirements Questionnaire", level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.add_paragraph(
            f"Session #{session.id} | Document: {session.document_name}\n"
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        doc.add_paragraph("─" * 60)

        questions = (
            GeneratedQuestion.query
            .filter_by(research_session_id=session.id)
            .order_by(GeneratedQuestion.order_index)
            .all()
        )

        # Group by category
        categories: dict[str, list] = {}
        for q in questions:
            categories.setdefault(q.category, []).append(q)

        for category, qs in categories.items():
            doc.add_heading(f"{category.title()} Requirements", level=2)
            table = doc.add_table(rows=1, cols=3)
            table.style = "Table Grid"
            hdr = table.rows[0].cells
            hdr[0].text = "#"
            hdr[1].text = "Question"
            hdr[2].text = "Answer"

            for idx, q in enumerate(qs, 1):
                row = table.add_row().cells
                row[0].text = str(idx)
                row[1].text = q.question
                row[2].text = q.answer or ""

            doc.add_paragraph("")

        tmp = tempfile.NamedTemporaryFile(suffix=".docx", delete=False)
        tmp_path = tmp.name
        tmp.close()
        doc.save(tmp_path)
        return tmp_path
