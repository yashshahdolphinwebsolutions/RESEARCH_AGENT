import json
from app.services.chromadb_service.service import ChromaDBService
from app.utils.llm_utils import get_llm_client

SYSTEM_PROMPT = """You are a senior technical consultant generating a comprehensive questionnaire.
Return ONLY a valid JSON array. No markdown, no explanation."""

QUESTION_PROMPT = """Based on the following requirement analysis, generate a comprehensive list of questions.

Analysis:
{analysis}

Original Text:
{raw_text}

Generate targeted questions for each category below. Return a JSON array where each item has:
- "question": string (the question text)
- "category": one of [business, technical, infrastructure, security, scalability, integration, compliance, clarification]
- "confidence": float between 0.0 and 1.0 (how critical this question is)

Focus on:
1. Missing information identified in analysis
2. Ambiguous requirements
3. Technical stack clarifications
4. Security and compliance gaps
5. Infrastructure and deployment needs
6. Integration requirements
7. Scalability concerns

Return ONLY the JSON array."""


from app.utils.logger_config import setup_logger

logger = setup_logger("question_agent", "question_agent.log")


class QuestionAgent:
    """
    Generates intelligent, context-aware clarification questions
    based on the structured requirement analysis.
    """

    def __init__(self):
        self.llm = get_llm_client()
        self.chromadb = ChromaDBService()

    def generate(self, analysis: dict, raw_text: str) -> list[dict]:
        """Generate questions and return list of question dicts."""
        logger.info("Starting clarification questions generation...")
        
        # Fetch standard questions from company KB
        query_text = f"{analysis.get('project_type', '')} {analysis.get('frontend', '')}"
        logger.info(f"Querying ChromaDB for standard questions context with: '{query_text}'")
        try:
            kb_context = self.chromadb.query(query_text, n_results=3)
            logger.info(f"ChromaDB returned {len(kb_context) if kb_context else 0} standard questions.")
        except Exception as e:
            logger.error(f"ChromaDB query failed: {str(e)}")
            kb_context = []

        prompt = QUESTION_PROMPT.format(
            analysis=json.dumps(analysis, indent=2),
            raw_text=raw_text[:3000],
        )

        logger.info("Sending question generation request to LLM...")
        try:
            response = self.llm.chat(system=SYSTEM_PROMPT, user=prompt)
            logger.info("Received question generation response from LLM.")
            logger.debug(f"LLM Question Response (first 500 chars): {response[:500]}...")
        except Exception as e:
            logger.error(f"LLM question generation failed: {str(e)}")
            raise e

        try:
            questions = json.loads(response)
            if not isinstance(questions, list):
                raise ValueError("Expected a JSON array")
            logger.info(f"Successfully parsed {len(questions)} questions from LLM response.")
            return questions
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"Failed to parse LLM response directly: {str(e)}. Trying bracket fallback...")
            start = response.find("[")
            end = response.rfind("]") + 1
            if start != -1 and end > start:
                try:
                    questions = json.loads(response[start:end])
                    if isinstance(questions, list):
                        logger.info(f"Successfully extracted and parsed {len(questions)} questions from fallback.")
                        return questions
                except Exception as ex:
                    logger.error(f"Bracket fallback parsing failed: {str(ex)}")
            logger.error(f"LLM returned invalid question array: {response}")
            raise ValueError(f"LLM returned invalid question array: {response[:200]}")
