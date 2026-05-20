from flask import Blueprint, request
from app.api.controllers.analyze_controller import AnalyzeController

analyze_bp = Blueprint("analyze", __name__)
controller = AnalyzeController()


@analyze_bp.post("/")
def analyze():
    """
    POST /api/analyze
    Body: { "session_id": 1 }
    Triggers requirement analysis + ChromaDB retrieval + tech stack detection.
    """
    data = request.get_json(force=True)
    return controller.analyze(data)


@analyze_bp.get("/<int:session_id>")
def get_analysis(session_id: int):
    """GET /api/analyze/<session_id> — Retrieve analysis result for a session."""
    return controller.get_analysis(session_id)


@analyze_bp.post("/confidence/check")
def confidence_check():
    """POST /api/analyze/confidence/check — Check confidence score for a session."""
    data = request.get_json(force=True)
    return controller.confidence_check(data)
