from datetime import datetime, timezone
from app.extensions import db


class QuestionCategory:
    BUSINESS = "business"
    TECHNICAL = "technical"
    INFRASTRUCTURE = "infrastructure"
    SECURITY = "security"
    SCALABILITY = "scalability"
    INTEGRATION = "integration"
    COMPLIANCE = "compliance"
    CLARIFICATION = "clarification"


class GeneratedQuestion(db.Model):
    """
    Stores each AI-generated question linked to a research session.
    """

    __tablename__ = "generated_questions"

    id = db.Column(db.Integer, primary_key=True)
    research_session_id = db.Column(
        db.Integer, db.ForeignKey("research_sessions.id"), nullable=False, index=True
    )
    question = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default=QuestionCategory.CLARIFICATION)
    confidence = db.Column(db.Float, default=0.0)
    answer = db.Column(db.Text, nullable=True)      # filled in during human review / editing
    order_index = db.Column(db.Integer, default=0)  # for display ordering
    is_required = db.Column(db.Boolean, default=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # ── Relationships ─────────────────────────────────────────────
    session = db.relationship("ResearchSession", back_populates="generated_questions")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "research_session_id": self.research_session_id,
            "question": self.question,
            "category": self.category,
            "confidence": self.confidence,
            "answer": self.answer,
            "order_index": self.order_index,
            "is_required": self.is_required,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Question {self.id} [{self.category}]>"
