from flask import jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.research_session import ResearchSession, SessionStatus
from app.agents.requirement_agent.agent import RequirementAgent
from app.agents.confidence_agent.agent import ConfidenceAgent
from app.agents.retry_agent.agent import RetryAgent
from app.agents.question_agent.agent import QuestionAgent
from app.services.validation_service.service import ValidationService
from app.services.approval_service.service import ApprovalService


class AnalyzeController:

    def __init__(self):
        self.req_agent = RequirementAgent()
        self.conf_agent = ConfidenceAgent()
        self.retry_agent = RetryAgent()
        self.question_agent = QuestionAgent()
        self.validator = ValidationService()
        self.approver = ApprovalService()

    @jwt_required()
    def analyze(self, data: dict):
        session_id = data.get("session_id")
        if not session_id:
            return jsonify({"error": "session_id is required"}), 400

        session = ResearchSession.query.get_or_404(session_id)
        if not session.raw_text:
            return jsonify({"error": "No text found for this session. Upload first."}), 422

        threshold = current_app.config["CONFIDENCE_THRESHOLD"]
        max_retries = current_app.config["MAX_RETRY_COUNT"]

        session.status = SessionStatus.ANALYZING
        db.session.commit()

        try:
            # Step 0: Check if requirement is related to software/IT industry
            scope_check = self.req_agent.check_industry_scope(session.raw_text)
            if not scope_check.get("is_software_project", True):
                rejection_msg = scope_check.get(
                    "rejection_reason",
                    "This requirements document is not within the supported software/IT domain."
                )
                session.status = SessionStatus.REJECTED
                session.failure_reason = rejection_msg
                self.approver.create_auto_rejection(session.id, rejection_msg)
                db.session.commit()
                return jsonify({
                    "session": session.to_dict(),
                    "analysis": None,
                    "needs_human_approval": False,
                    "rejected": True,
                    "message": rejection_msg
                }), 200

            # Step 1: Run requirement analysis
            analysis = self.req_agent.analyze(session.raw_text)

            # Step 2: Generate questions
            questions_data = self.question_agent.generate(
                analysis=analysis,
                raw_text=session.raw_text,
            )

            # Step 3: Score confidence on questions
            conf_result = self.conf_agent.evaluate_questions(
                questions=questions_data,
                analysis=analysis,
                raw_text=session.raw_text,
            )
            confidence = float(conf_result.get("confidence_score", 0.5))
            session.confidence_score = confidence
            session.retry_count = 0

            # Step 4: Retry loop if below threshold
            while confidence < threshold and session.retry_count < max_retries:
                session.status = SessionStatus.RETRYING
                session.retry_count += 1
                db.session.commit()

                # Re-run analysis taking previous analysis, questions, and confidence feedback into account
                analysis = self.retry_agent.retry_analysis_with_feedback(
                    analysis=analysis,
                    questions=questions_data,
                    feedback=conf_result,
                    raw_text=session.raw_text,
                    retry_count=session.retry_count,
                )

                # Re-generate questions
                questions_data = self.question_agent.generate(
                    analysis=analysis,
                    raw_text=session.raw_text,
                )

                # Re-evaluate confidence
                conf_result = self.conf_agent.evaluate_questions(
                    questions=questions_data,
                    analysis=analysis,
                    raw_text=session.raw_text,
                )
                confidence = float(conf_result.get("confidence_score", 0.5))
                session.confidence_score = confidence

            # Step 5: Validate tech stack
            session.status = SessionStatus.VALIDATING
            db.session.commit()

            validation_result = self.validator.validate(analysis)
            session.tech_stack_validated = validation_result["is_supported"]
            session.analysis_result = {**analysis, "validation": validation_result}

            # Step 6: Persist the generated questions in the DB
            try:
                from app.models.generated_question import GeneratedQuestion
                # Delete any existing questions for this session to avoid accumulation
                GeneratedQuestion.query.filter_by(research_session_id=session.id).delete()
                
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
                logger.error(f"Persisting questions failed: {str(e)}")

            # Step 7: Determine next step
            needs_human = (
                not validation_result["is_supported"]
                or confidence < threshold
                or session.retry_count >= max_retries
            )

            if needs_human:
                trigger = self.approver.determine_trigger(
                    validation_result, confidence, session.retry_count, max_retries
                )
                self.approver.create_approval_request(session.id, trigger)
                session.status = SessionStatus.AWAITING_APPROVAL
            else:
                session.status = SessionStatus.QUESTIONING
                self.approver.create_auto_approval(session.id)

            db.session.commit()

            return jsonify({
                "session": session.to_dict(),
                "analysis": session.analysis_result,
                "needs_human_approval": needs_human,
            }), 200

        except Exception as e:
            session.status = SessionStatus.FAILED
            session.failure_reason = str(e)
            db.session.commit()
            return jsonify({"error": f"Analysis failed: {str(e)}"}), 500

    @jwt_required()
    def get_analysis(self, session_id: int):
        session = ResearchSession.query.get_or_404(session_id)
        return jsonify({
            "session": session.to_dict(),
            "analysis": session.analysis_result,
        }), 200

    @jwt_required()
    def confidence_check(self, data: dict):
        session_id = data.get("session_id")
        session = ResearchSession.query.get_or_404(session_id)
        threshold = current_app.config["CONFIDENCE_THRESHOLD"]

        return jsonify({
            "session_id": session.id,
            "confidence_score": session.confidence_score,
            "retry_count": session.retry_count,
            "threshold": threshold,
            "passes": session.confidence_score >= threshold,
            "status": session.status,
        }), 200
