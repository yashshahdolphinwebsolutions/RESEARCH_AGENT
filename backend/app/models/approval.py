from datetime import datetime, timezone
from app.extensions import db


class ApprovalStatus:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_REVISION = "needs_revision"


class ApprovalTrigger:
    UNSUPPORTED_TECH = "unsupported_tech"
    LOW_CONFIDENCE = "low_confidence"
    MAX_RETRY_EXCEEDED = "max_retry_exceeded"
    AMBIGUOUS_REQUIREMENTS = "ambiguous_requirements"
    SECURITY_CRITICAL = "security_critical"
    MANUAL = "manual"


class Approval(db.Model):
    """
    Human-in-the-loop approval record for a research session.
    A session may have multiple approval rounds.
    """

    __tablename__ = "approvals"

    id = db.Column(db.Integer, primary_key=True)
    research_session_id = db.Column(
        db.Integer, db.ForeignKey("research_sessions.id"), nullable=False, index=True
    )
    reviewer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)

    trigger_reason = db.Column(db.String(50), default=ApprovalTrigger.MANUAL)
    status = db.Column(db.String(30), default=ApprovalStatus.PENDING, nullable=False)
    comments = db.Column(db.Text, nullable=True)
    manual_edits = db.Column(db.JSON, nullable=True)  # reviewer-made edits to analysis

    approved_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # ── Relationships ─────────────────────────────────────────────
    session = db.relationship("ResearchSession", back_populates="approvals")
    reviewer = db.relationship("User", back_populates="approvals_given", foreign_keys=[reviewer_id])

    def approve(self, reviewer_id: int, comments: str = "") -> None:
        self.status = ApprovalStatus.APPROVED
        self.reviewer_id = reviewer_id
        self.comments = comments
        self.approved_at = datetime.now(timezone.utc)

    def reject(self, reviewer_id: int, comments: str = "") -> None:
        self.status = ApprovalStatus.REJECTED
        self.reviewer_id = reviewer_id
        self.comments = comments
        self.approved_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "research_session_id": self.research_session_id,
            "reviewer_id": self.reviewer_id,
            "trigger_reason": self.trigger_reason,
            "status": self.status,
            "comments": self.comments,
            "manual_edits": self.manual_edits,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Approval {self.id} [{self.status}] session={self.research_session_id}>"
