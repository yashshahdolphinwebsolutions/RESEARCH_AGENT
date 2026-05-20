import os
from flask import jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.research_session import ResearchSession, SessionStatus
from app.services.extraction_service.service import ExtractionService
from app.utils.file_utils import allowed_file, save_uploaded_file


class UploadController:

    def __init__(self):
        self.extractor = ExtractionService()

    @jwt_required()
    def upload_file(self, files, form):
        user_id = int(get_jwt_identity())

        if "file" not in files:
            return jsonify({"error": "No file part in request"}), 400

        file = files["file"]
        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400

        if not allowed_file(file.filename, current_app.config["ALLOWED_EXTENSIONS"]):
            return jsonify({"error": "File type not allowed. Use PDF, DOCX, or TXT"}), 415

        # Save file to disk
        upload_dir = current_app.config["UPLOAD_FOLDER"]
        saved_path, original_name = save_uploaded_file(file, upload_dir)

        # Extract text
        try:
            raw_text = self.extractor.extract(saved_path)
        except Exception as e:
            return jsonify({"error": f"Text extraction failed: {str(e)}"}), 422

        # Create research session
        session = ResearchSession(
            user_id=user_id,
            document_name=original_name,
            document_path=saved_path,
            input_type="upload",
            raw_text=raw_text,
            status=SessionStatus.PENDING,
        )
        db.session.add(session)
        db.session.commit()

        return jsonify({
            "message": "File uploaded and text extracted successfully",
            "session": session.to_dict(),
            "text_preview": raw_text[:500] + "..." if len(raw_text) > 500 else raw_text,
        }), 201

    @jwt_required()
    def upload_text(self, data: dict):
        user_id = int(get_jwt_identity())
        text = data.get("text", "").strip()

        if not text:
            return jsonify({"error": "text field is required"}), 400

        if len(text) < 50:
            return jsonify({"error": "Text too short — provide meaningful requirements"}), 400

        session = ResearchSession(
            user_id=user_id,
            document_name="Manual Input",
            input_type="manual",
            raw_text=text,
            status=SessionStatus.PENDING,
        )
        db.session.add(session)
        db.session.commit()

        return jsonify({
            "message": "Text input accepted",
            "session": session.to_dict(),
        }), 201

    @jwt_required()
    def get_session_text(self, session_id: int):
        session = ResearchSession.query.get_or_404(session_id)
        return jsonify({
            "session_id": session.id,
            "document_name": session.document_name,
            "raw_text": session.raw_text,
            "status": session.status,
        }), 200

    @jwt_required()
    def download_file(self, session_id: int):
        from flask import send_file
        import os
        
        session = ResearchSession.query.get_or_404(session_id)
        if not session.document_path:
            return jsonify({"error": "No file path associated with session"}), 404

        file_path = os.path.abspath(session.document_path)
        if not os.path.exists(file_path):
            return jsonify({"error": f"File not found on server at {file_path}"}), 404
            
        return send_file(
            file_path,
            as_attachment=True,
            download_name=session.document_name
        )
