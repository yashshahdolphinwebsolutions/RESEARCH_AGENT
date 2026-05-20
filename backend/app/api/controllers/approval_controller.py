from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.approval import Approval, ApprovalStatus, ApprovalTrigger
from app.models.research_session import ResearchSession, SessionStatus
from app.models.user import User, UserRole
from app.models.generated_question import GeneratedQuestion


class ApprovalController:

    @jwt_required()
    def create_approval(self, data: dict):
        session_id = data.get("session_id")
        trigger = data.get("trigger_reason", ApprovalTrigger.MANUAL)
        if not session_id:
            return jsonify({"error": "session_id is required"}), 400

        session = ResearchSession.query.get_or_404(session_id)
        approval = Approval(
            research_session_id=session.id,
            trigger_reason=trigger,
            status=ApprovalStatus.PENDING,
        )
        session.status = SessionStatus.AWAITING_APPROVAL
        db.session.add(approval)
        db.session.commit()

        return jsonify({"approval": approval.to_dict()}), 201

    @jwt_required()
    def list_pending(self):
        user_id = int(get_jwt_identity())
        user = User.query.get_or_404(user_id)
        if user.role not in (UserRole.ADMIN, UserRole.REVIEWER):
            return jsonify({"error": "Only reviewers and admins can view pending approvals"}), 403

        pending = Approval.query.filter_by(status=ApprovalStatus.PENDING).all()
        return jsonify({
            "pending": [self._approval_with_session(a) for a in pending],
            "total": len(pending),
        }), 200

    @jwt_required()
    def list_history(self):
        """Return all resolved (approved / rejected) approvals with session data."""
        user_id = int(get_jwt_identity())
        user = User.query.get_or_404(user_id)
        if user.role not in (UserRole.ADMIN, UserRole.REVIEWER):
            return jsonify({"error": "Permission denied"}), 403

        resolved = (
            Approval.query
            .filter(Approval.status.in_([ApprovalStatus.APPROVED, ApprovalStatus.REJECTED]))
            .order_by(Approval.approved_at.desc())
            .all()
        )
        return jsonify({
            "history": [self._approval_with_session(a) for a in resolved],
            "total": len(resolved),
        }), 200

    @jwt_required()
    def get_approval_detail(self, approval_id: int):
        """Return a single approval with its full session analysis."""
        approval = Approval.query.get_or_404(approval_id)
        return jsonify(self._approval_with_session(approval)), 200

    # ── helpers ──────────────────────────────────────────────────────

    def _approval_with_session(self, approval: Approval) -> dict:
        """Merge approval dict with its research session data."""
        data = approval.to_dict()
        session = ResearchSession.query.get(approval.research_session_id)
        if session:
            data["session"] = {
                "id": session.id,
                "document_name": session.document_name,
                "input_type": session.input_type,
                "raw_text": session.raw_text,
                "status": session.status,
                "confidence_score": session.confidence_score,
                "retry_count": session.retry_count,
                "tech_stack_validated": session.tech_stack_validated,
                "analysis_result": session.analysis_result,
                "failure_reason": session.failure_reason,
                "created_at": session.created_at.isoformat(),
                "updated_at": session.updated_at.isoformat(),
            }
        else:
            data["session"] = None
        return data

    @jwt_required()
    def approve(self, approval_id: int, data: dict):
        user_id = int(get_jwt_identity())
        user = User.query.get_or_404(user_id)
        if user.role not in (UserRole.ADMIN, UserRole.REVIEWER):
            return jsonify({"error": "Permission denied"}), 403

        approval = Approval.query.get_or_404(approval_id)
        if approval.status != ApprovalStatus.PENDING:
            return jsonify({"error": "Approval already resolved"}), 409

        comments = data.get("comments", "")
        manual_edits = data.get("manual_edits")
        approval.approve(user_id, comments)
        if manual_edits:
            approval.manual_edits = manual_edits

        # Update session status
        session = ResearchSession.query.get(approval.research_session_id)
        if session:
            session.status = SessionStatus.QUESTIONING
            if manual_edits:
                updated_analysis = dict(session.analysis_result or {})
                for key in ["business_requirements", "functional_requirements", "non_functional_requirements", "missing_information"]:
                    if key in manual_edits:
                        updated_analysis[key] = manual_edits[key]
                session.analysis_result = updated_analysis
                # Delete existing questions to force regeneration based on manual edits
                GeneratedQuestion.query.filter_by(research_session_id=session.id).delete()

            # Auto-generate questions if not already present
            existing = GeneratedQuestion.query.filter_by(research_session_id=session.id).first()
            if not existing:
                try:
                    from app.agents.question_agent.agent import QuestionAgent
                    agent = QuestionAgent()
                    questions_data = agent.generate(
                        analysis=session.analysis_result,
                        raw_text=session.raw_text,
                    )
                    for idx, q in enumerate(questions_data):
                        obj = GeneratedQuestion(
                            research_session_id=session.id,
                            question=q["question"],
                            category=q.get("category", "clarification"),
                            confidence=q.get("confidence", 0.8),
                            order_index=idx,
                        )
                        db.session.add(obj)
                except Exception as e:
                    import logging
                    logger = logging.getLogger("question_agent")
                    logger.error(f"Auto question generation on approve failed: {str(e)}")
        db.session.commit()

        return jsonify({"approval": approval.to_dict()}), 200

    @jwt_required()
    def reject(self, approval_id: int, data: dict):
        user_id = int(get_jwt_identity())
        user = User.query.get_or_404(user_id)
        if user.role not in (UserRole.ADMIN, UserRole.REVIEWER):
            return jsonify({"error": "Permission denied"}), 403

        approval = Approval.query.get_or_404(approval_id)
        if approval.status != ApprovalStatus.PENDING:
            return jsonify({"error": "Approval already resolved"}), 409

        approval.reject(user_id, data.get("comments", ""))
        session = ResearchSession.query.get(approval.research_session_id)
        if session:
            session.status = SessionStatus.REJECTED
        db.session.commit()

        return jsonify({"approval": approval.to_dict()}), 200
