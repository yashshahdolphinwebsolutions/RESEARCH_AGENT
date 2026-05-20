from datetime import datetime, timezone
from app.extensions import db


class SessionStatus:
    PENDING = "pending"
    EXTRACTING = "extracting"
    ANALYZING = "analyzing"
    QUESTIONING = "questioning"
    VALIDATING = "validating"
    RETRYING = "retrying"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"


class ResearchSession(db.Model):
    """
    Core entity that tracks one end-to-end research workflow cycle.
    """

    __tablename__ = "research_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    # ── Input metadata ────────────────────────────────────────────
    document_name = db.Column(db.String(255), nullable=True)
    document_path = db.Column(db.String(500), nullable=True)   # server-side file path
    input_type = db.Column(db.String(20), default="upload")    # upload | manual
    raw_text = db.Column(db.Text, nullable=True)               # extracted / manual text

    # ── Analysis results ──────────────────────────────────────────
    analysis_result = db.Column(db.JSON, nullable=True)        # structured JSON from LLM
    tech_stack_validated = db.Column(db.Boolean, default=False)

    # ── Confidence & retry tracking ───────────────────────────────
    confidence_score = db.Column(db.Float, default=0.0)
    retry_count = db.Column(db.Integer, default=0)

    # ── Lifecycle ─────────────────────────────────────────────────
    status = db.Column(db.String(30), default=SessionStatus.PENDING, nullable=False)
    failure_reason = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # ── Relationships ─────────────────────────────────────────────
    user = db.relationship("User", back_populates="research_sessions")
    generated_questions = db.relationship(
        "GeneratedQuestion",
        back_populates="session",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    approvals = db.relationship(
        "Approval", back_populates="session", lazy="dynamic", cascade="all, delete-orphan"
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "document_name": self.document_name,
            "input_type": self.input_type,
            "analysis_result": self.analysis_result,
            "tech_stack_validated": self.tech_stack_validated,
            "confidence_score": self.confidence_score,
            "retry_count": self.retry_count,
            "status": self.status,
            "failure_reason": self.failure_reason,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return f"<ResearchSession {self.id} [{self.status}]>"
