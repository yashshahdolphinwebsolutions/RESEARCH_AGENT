from app.models.approval import Approval, ApprovalStatus, ApprovalTrigger
from app.extensions import db


class ApprovalService:
    """Business logic for creating and managing approval requests."""

    def determine_trigger(
        self,
        validation_result: dict,
        confidence: float,
        retry_count: int,
        max_retries: int,
    ) -> str:
        """Determine the primary reason an approval was triggered."""
        if not validation_result.get("is_supported"):
            return ApprovalTrigger.UNSUPPORTED_TECH
        if retry_count >= max_retries:
            return ApprovalTrigger.MAX_RETRY_EXCEEDED
        if confidence < 0.5:
            return ApprovalTrigger.AMBIGUOUS_REQUIREMENTS
        return ApprovalTrigger.LOW_CONFIDENCE

    def create_approval_request(self, session_id: int, trigger: str) -> Approval:
        """Create and persist a new approval record."""
        approval = Approval(
            research_session_id=session_id,
            trigger_reason=trigger,
            status=ApprovalStatus.PENDING,
        )
        db.session.add(approval)
        db.session.flush()  # Get ID without committing
        return approval

    def create_auto_approval(self, session_id: int) -> Approval:
        """Create a pre-approved approval record for sessions that bypass human review."""
        from datetime import datetime, timezone
        approval = Approval(
            research_session_id=session_id,
            trigger_reason="auto",
            status=ApprovalStatus.APPROVED,
            comments="Automatically approved due to high confidence and supported technology stack.",
            approved_at=datetime.now(timezone.utc),
        )
        db.session.add(approval)
        db.session.flush()
        return approval

    def create_auto_rejection(self, session_id: int, comments: str) -> Approval:
        """Create a pre-rejected approval record for sessions that are out of scope."""
        from datetime import datetime, timezone
        approval = Approval(
            research_session_id=session_id,
            trigger_reason="non_tech",
            status=ApprovalStatus.REJECTED,
            comments=comments,
            approved_at=datetime.now(timezone.utc),
        )
        db.session.add(approval)
        db.session.flush()
        return approval

    def get_pending_for_session(self, session_id: int):
        return Approval.query.filter_by(
            research_session_id=session_id,
            status=ApprovalStatus.PENDING,
        ).first()
