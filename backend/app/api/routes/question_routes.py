from flask import Blueprint, request
from app.api.controllers.question_controller import QuestionController

question_bp = Blueprint("question", __name__)
controller = QuestionController()


@question_bp.post("/generate")
def generate_questions():
    """POST /api/questions/generate — Generate clarification questions for a session."""
    data = request.get_json(force=True)
    return controller.generate(data)


@question_bp.get("/<int:session_id>")
def get_questions(session_id: int):
    """GET /api/questions/<session_id> — Fetch all questions for a session."""
    return controller.get_questions(session_id)


@question_bp.put("/<int:question_id>/answer")
def update_answer(question_id: int):
    """PUT /api/questions/<question_id>/answer — Save a reviewer's answer to a question."""
    data = request.get_json(force=True)
    return controller.update_answer(question_id, data)
