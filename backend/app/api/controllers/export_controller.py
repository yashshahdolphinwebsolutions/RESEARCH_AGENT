from flask import send_file, jsonify
from flask_jwt_extended import jwt_required
from app.models.research_session import ResearchSession
from app.services.export_service.service import ExportService


class ExportController:

    def __init__(self):
        self.exporter = ExportService()

    @jwt_required()
    def export_pdf(self, session_id: int):
        session = ResearchSession.query.get_or_404(session_id)
        try:
            pdf_path = self.exporter.export_pdf(session)
            return send_file(
                pdf_path,
                as_attachment=True,
                download_name=f"questionnaire_{session_id}.pdf",
                mimetype="application/pdf",
            )
        except Exception as e:
            return jsonify({"error": f"PDF export failed: {str(e)}"}), 500

    @jwt_required()
    def export_docx(self, session_id: int):
        session = ResearchSession.query.get_or_404(session_id)
        try:
            docx_path = self.exporter.export_docx(session)
            return send_file(
                docx_path,
                as_attachment=True,
                download_name=f"questionnaire_{session_id}.docx",
                mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        except Exception as e:
            return jsonify({"error": f"DOCX export failed: {str(e)}"}), 500
