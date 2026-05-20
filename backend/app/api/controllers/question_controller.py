from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.research_session import ResearchSession, SessionStatus
from app.models.generated_question import GeneratedQuestion
from app.agents.question_agent.agent import QuestionAgent


class QuestionController:

    def __init__(self):
        self.agent = QuestionAgent()

    @jwt_required()
    def generate(self, data: dict):
        session_id = data.get("session_id")
        if not session_id:
            return jsonify({"error": "session_id is required"}), 400

        session = ResearchSession.query.get_or_404(session_id)
        if not session.analysis_result:
            return jsonify({"error": "Run /api/analyze first to produce an analysis"}), 422

        # Generate questions via LLM agent
        try:
            questions_data = self.agent.generate(
                analysis=session.analysis_result,
                raw_text=session.raw_text,
            )
        except Exception as e:
            return jsonify({"error": f"Question generation failed: {str(e)}"}), 500

        # Persist questions
        created = []
        for idx, q in enumerate(questions_data):
            obj = GeneratedQuestion(
                research_session_id=session.id,
                question=q["question"],
                category=q.get("category", "clarification"),
                confidence=q.get("confidence", 0.8),
                order_index=idx,
            )
            db.session.add(obj)
            created.append(obj)

        session.status = SessionStatus.QUESTIONING
        db.session.commit()

        return jsonify({
            "session_id": session.id,
            "questions": [q.to_dict() for q in created],
            "total": len(created),
        }), 201

    @jwt_required()
    def get_questions(self, session_id: int):
        session = ResearchSession.query.get_or_404(session_id)
        questions = (
            GeneratedQuestion.query
            .filter_by(research_session_id=session_id)
            .order_by(GeneratedQuestion.order_index)
            .all()
        )

        # If no questions generated yet and session is questioning, automatically generate them
        if not questions and session.status == SessionStatus.QUESTIONING:
            try:
                # Generate questions via LLM agent
                questions_data = self.agent.generate(
                    analysis=session.analysis_result,
                    raw_text=session.raw_text,
                )
                
                # Persist questions
                created = []
                for idx, q in enumerate(questions_data):
                    obj = GeneratedQuestion(
                        research_session_id=session.id,
                        question=q["question"],
                        category=q.get("category", "clarification"),
                        confidence=q.get("confidence", 0.8),
                        order_index=idx,
                    )
                    db.session.add(obj)
                    created.append(obj)
                
                db.session.commit()
                questions = created
            except Exception as e:
                import logging
                logger = logging.getLogger("question_agent")
                logger.error(f"Auto question generation failed: {str(e)}")

        return jsonify({
            "session_id": session_id,
            "questions": [q.to_dict() for q in questions],
            "total": len(questions),
        }), 200

    @jwt_required()
    def update_answer(self, question_id: int, data: dict):
        question = GeneratedQuestion.query.get_or_404(question_id)
        answer = data.get("answer", "").strip()
        if not answer:
            return jsonify({"error": "answer is required"}), 400
        question.answer = answer
        db.session.commit()
        return jsonify({"question": question.to_dict()}), 200
