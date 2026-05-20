from flask import Blueprint, request
from app.api.controllers.upload_controller import UploadController

upload_bp = Blueprint("upload", __name__)
controller = UploadController()


@upload_bp.post("/")
def upload_file():
    """
    POST /api/upload
    Accepts: multipart/form-data  →  file (PDF / DOCX / TXT)
             OR application/json  →  { "text": "..." }  (manual input)
    """
    # Manual text input
    if request.content_type and "application/json" in request.content_type:
        data = request.get_json(force=True)
        return controller.upload_text(data)

    # File upload
    return controller.upload_file(request.files, request.form)


@upload_bp.get("/<int:session_id>")
def get_upload(session_id: int):
    """GET /api/upload/<session_id> — Retrieve extracted text for a session."""
    return controller.get_session_text(session_id)

@upload_bp.get("/<int:session_id>/download")
def download_file(session_id: int):
    """GET /api/upload/<session_id>/download — Download the original file."""
    return controller.download_file(session_id)
