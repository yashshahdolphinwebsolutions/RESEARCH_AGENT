from flask import Blueprint, request
from app.api.controllers.export_controller import ExportController

export_bp = Blueprint("export", __name__)
controller = ExportController()


@export_bp.get("/pdf/<int:session_id>")
def export_pdf(session_id: int):
    """GET /api/export/pdf/<session_id> — Download questionnaire as styled PDF."""
    return controller.export_pdf(session_id)


@export_bp.get("/docx/<int:session_id>")
def export_docx(session_id: int):
    """GET /api/export/docx/<session_id> — Download questionnaire as DOCX."""
    return controller.export_docx(session_id)
