import json
from app.utils.llm_utils import get_llm_client

SYSTEM_PROMPT = """You are a quality assurance AI that evaluates requirement analysis completeness.
Return ONLY valid JSON."""

CONFIDENCE_PROMPT = """Evaluate how complete and confident this requirement analysis is.

Original Text:
{raw_text}

Analysis Result:
{analysis}

Score based on:
1. Are core fields populated (project_type, frontend, backend, database)? (30%)
2. Are functional requirements clearly listed? (20%)
3. Is missing_information minimal? (20%)
4. Are ambiguities resolved? (15%)
5. Are security and scalability addressed? (15%)

Return JSON:
{{
  "confidence_score": <float 0.0-1.0>,
  "weak_areas": [<list of areas needing improvement>],
  "reasoning": "<brief explanation>"
}}"""

SYSTEM_PROMPT_QUESTIONS = """You are a quality assurance AI that evaluates the correctness, relevance, and coverage of generated clarification questions.
Return ONLY valid JSON."""

CONFIDENCE_PROMPT_QUESTIONS = """Evaluate how correct, relevant, and comprehensive the generated clarification questions are, compared to the original requirements text and the structured analysis result.

Original Text:
{raw_text}

Requirement Analysis Result:
{analysis}

Generated Clarification Questions:
{questions}

Score based on:
1. Correctness: Are the questions logically sound and not making incorrect/hallucinated assumptions about the requirements? (35%)
2. Relevance: Are the questions related to the requirements and necessary to clarify missing details, ambiguities, or technical choices? (35%)
3. Coverage: Do the questions cover the key weak/missing areas in the requirements analysis? (30%)

Return JSON:
{{
  "confidence_score": <float 0.0-1.0>,
  "weak_areas": [<list of reasons why questions are incorrect, unrelated, or missing critical aspects>],
  "reasoning": "<brief explanation of the score>"
}}"""


from app.utils.logger_config import setup_logger

logger = setup_logger("confidence_agent", "confidence_agent.log")


class ConfidenceAgent:
    """
    Evaluates the quality and completeness of requirement analysis
    and returns a confidence score (0.0 - 1.0).
    """

    def __init__(self):
        self.llm = get_llm_client()

    def score(self, analysis: dict, raw_text: str) -> float:
        """Return a float confidence score between 0.0 and 1.0."""
        logger.info("Scoring requirement analysis confidence...")
        prompt = CONFIDENCE_PROMPT.format(
            raw_text=raw_text[:2000],
            analysis=json.dumps(analysis, indent=2),
        )

        try:
            response = self.llm.chat(system=SYSTEM_PROMPT, user=prompt)
            logger.info("Received confidence evaluation from LLM.")
            logger.debug(f"LLM Confidence Response: {response}")
        except Exception as e:
            logger.error(f"LLM confidence check failed: {str(e)}")
            return 0.5

        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Confidence LLM response is not direct JSON. Attempting bracket fallback...")
            start = response.find("{")
            end = response.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    result = json.loads(response[start:end])
                except Exception as e:
                    logger.error(f"Confidence bracket fallback parsing failed: {str(e)}")
                    return 0.5
            else:
                logger.error("No JSON brackets found in confidence LLM response. Returning default 0.5")
                return 0.5  # Default mid-score on parse failure

        score_val = float(result.get("confidence_score", 0.5))
        logger.info(f"Evaluated confidence score: {score_val}")
        return score_val

    def full_score(self, analysis: dict, raw_text: str) -> dict:
        """Return the full scoring dict including weak areas."""
        logger.info("Computing full confidence score evaluation...")
        prompt = CONFIDENCE_PROMPT.format(
            raw_text=raw_text[:2000],
            analysis=json.dumps(analysis, indent=2),
        )
        try:
            response = self.llm.chat(system=SYSTEM_PROMPT, user=prompt)
            logger.info("Received full confidence evaluation from LLM.")
            logger.debug(f"LLM Full Confidence Response: {response}")
        except Exception as e:
            logger.error(f"LLM full confidence check failed: {str(e)}")
            return {"confidence_score": 0.5, "weak_areas": [], "reasoning": f"LLM error: {str(e)}"}

        try:
            result = json.loads(response)
            logger.info("Successfully parsed full confidence evaluation.")
            return result
        except Exception as e:
            logger.error(f"Parsing full confidence evaluation failed: {str(e)}")
            return {"confidence_score": 0.5, "weak_areas": [], "reasoning": "Parse error"}

    def score_questions(self, questions: list[dict], analysis: dict, raw_text: str) -> float:
        """Return a float confidence score between 0.0 and 1.0 for the generated questions."""
        res = self.evaluate_questions(questions, analysis, raw_text)
        return float(res.get("confidence_score", 0.5))

    def evaluate_questions(self, questions: list[dict], analysis: dict, raw_text: str) -> dict:
        """Return the full evaluation dict containing confidence_score, weak_areas, and reasoning."""
        logger.info("Evaluating generated questions confidence...")
        prompt = CONFIDENCE_PROMPT_QUESTIONS.format(
            raw_text=raw_text[:2000],
            analysis=json.dumps(analysis, indent=2),
            questions=json.dumps(questions, indent=2),
        )

        try:
            response = self.llm.chat(system=SYSTEM_PROMPT_QUESTIONS, user=prompt)
            logger.info("Received questions confidence evaluation from LLM.")
            logger.debug(f"LLM Questions Confidence Response: {response}")
        except Exception as e:
            logger.error(f"LLM questions confidence check failed: {str(e)}")
            return {"confidence_score": 0.5, "weak_areas": [f"LLM error: {str(e)}"], "reasoning": "LLM failed"}

        try:
            result = json.loads(response)
            logger.info("Successfully parsed questions confidence evaluation.")
            return result
        except json.JSONDecodeError:
            logger.warning("Questions confidence LLM response is not direct JSON. Attempting bracket fallback...")
            start = response.find("{")
            end = response.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    result = json.loads(response[start:end])
                    logger.info("Successfully parsed questions confidence evaluation from bracket fallback.")
                    return result
                except Exception as e:
                    logger.error(f"Questions confidence bracket fallback parsing failed: {str(e)}")
            logger.error("No valid JSON found in questions confidence LLM response. Returning default.")
            return {"confidence_score": 0.5, "weak_areas": ["Parse error on LLM response"], "reasoning": "JSON parse failure"}
