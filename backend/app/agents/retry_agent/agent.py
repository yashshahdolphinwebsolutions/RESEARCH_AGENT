import json
from app.services.chromadb_service.service import ChromaDBService
from app.utils.llm_utils import get_llm_client

SYSTEM_PROMPT = """You are an expert requirements analyst improving a previously incomplete analysis.
Return ONLY valid JSON."""

RETRY_PROMPT = """The previous requirement analysis scored below the confidence threshold.
Retry #{retry_count} — improve the analysis by addressing the weak areas.

Original Text:
{raw_text}

Previous Analysis:
{analysis}

Instructions:
1. Fill in all null or empty fields where possible
2. Resolve ambiguities using reasonable assumptions (note them in ambiguities)
3. Expand missing_information with specific questions if truly unknown
4. Re-examine the tech stack for consistency
5. Ensure security_requirements and scalability_concerns are addressed
6. Use broader context from the text to infer missing details

Return the COMPLETE improved analysis JSON with ALL original keys preserved."""

RETRY_QUESTIONS_FEEDBACK_PROMPT = """The previous requirement analysis and generated questions failed the confidence check.
Retry #{retry_count} — perform the requirement analysis again to make it more complete, correct, and address the specific gaps that led to low confidence.

Original Text:
{raw_text}

Previous Analysis:
{analysis}

Previous Questions:
{questions}

Confidence Agent Feedback:
{feedback}

Instructions:
1. Fix any incorrect assumptions or stack mappings identified in the feedback.
2. Fill in all null or empty fields where possible.
3. Resolve ambiguities using reasonable assumptions (note them in ambiguities).
4. Explicitly state the missing information so the question agent can generate better, more relevant questions next time.
5. Use broader context from the text to infer details.

Return the COMPLETE improved analysis JSON with ALL original keys preserved."""

FALLBACK_PROMPTS = [
    "Focus specifically on the business goals and KPIs mentioned.",
    "Examine technical keywords and infer the architecture.",
    "Look for implicit requirements not explicitly stated.",
]


from app.utils.logger_config import setup_logger

logger = setup_logger("retry_agent", "retry_agent.log")


class RetryAgent:
    """
    Improves a low-confidence analysis through targeted re-prompting.
    Uses expanding context and fallback strategies on each retry.
    """

    def __init__(self):
        self.llm = get_llm_client()
        self.chromadb = ChromaDBService()

    def retry(self, analysis: dict, raw_text: str, retry_count: int) -> dict:
        """Re-run analysis with improvement prompts."""
        logger.info(f"Retrying analysis: Attempt #{retry_count}")
        # Get additional KB context on retry
        query_text = analysis.get("project_type", raw_text[:200])
        logger.info(f"Querying ChromaDB for retry context with: '{query_text}'")
        try:
            kb_results = self.chromadb.query(
                query_text,
                n_results=min(3 + retry_count, 8),
            )
            logger.info(f"ChromaDB returned {len(kb_results) if kb_results else 0} context documents.")
        except Exception as e:
            logger.error(f"ChromaDB retry query failed: {str(e)}")
            kb_results = []

        kb_context = "\n".join(kb_results) if kb_results else ""

        # Add a fallback hint for later retries
        fallback = ""
        if retry_count <= len(FALLBACK_PROMPTS):
            fallback = FALLBACK_PROMPTS[retry_count - 1]
            logger.info(f"Using fallback prompt hint: '{fallback}'")

        prompt = RETRY_PROMPT.format(
            retry_count=retry_count,
            raw_text=raw_text[:4000],
            analysis=json.dumps(analysis, indent=2),
        )
        if fallback:
            prompt += f"\n\nAdditional hint: {fallback}"
        if kb_context:
            prompt += f"\n\nCompany KB context:\n{kb_context}"

        logger.info("Sending retry analysis request to LLM...")
        try:
            response = self.llm.chat(system=SYSTEM_PROMPT, user=prompt)
            logger.info("Received retry analysis response from LLM.")
            logger.debug(f"LLM Retry Response (first 500 chars): {response[:500]}...")
        except Exception as e:
            logger.error(f"LLM retry call failed: {str(e)}")
            return analysis

        try:
            result = json.loads(response)
            logger.info("Successfully parsed retry analysis response.")
            return result
        except json.JSONDecodeError:
            logger.warning("Retry LLM response is not direct JSON. Attempting bracket fallback...")
            start = response.find("{")
            end = response.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    result = json.loads(response[start:end])
                    logger.info("Successfully parsed retry analysis from fallback.")
                    return result
                except Exception as e:
                    logger.error(f"Retry bracket fallback parsing failed: {str(e)}")
            logger.error(f"LLM returned invalid JSON for retry: {response}")
            # If still failing, return original analysis unchanged
            return analysis

    def retry_analysis_with_feedback(
        self,
        analysis: dict,
        questions: list[dict],
        feedback: dict,
        raw_text: str,
        retry_count: int,
    ) -> dict:
        """Re-run requirement analysis taking previous analysis, questions, and confidence feedback into account."""
        logger.info(f"Retrying analysis with feedback: Attempt #{retry_count}")
        # Get additional KB context on retry
        query_text = analysis.get("project_type", raw_text[:200])
        logger.info(f"Querying ChromaDB for retry context with: '{query_text}'")
        try:
            kb_results = self.chromadb.query(
                query_text,
                n_results=min(3 + retry_count, 8),
            )
            logger.info(f"ChromaDB returned {len(kb_results) if kb_results else 0} context documents.")
        except Exception as e:
            logger.error(f"ChromaDB retry query failed: {str(e)}")
            kb_results = []

        kb_context = "\n".join(kb_results) if kb_results else ""

        # Add a fallback hint for later retries
        fallback = ""
        if retry_count <= len(FALLBACK_PROMPTS):
            fallback = FALLBACK_PROMPTS[retry_count - 1]
            logger.info(f"Using fallback prompt hint: '{fallback}'")

        prompt = RETRY_QUESTIONS_FEEDBACK_PROMPT.format(
            retry_count=retry_count,
            raw_text=raw_text[:4000],
            analysis=json.dumps(analysis, indent=2),
            questions=json.dumps(questions, indent=2),
            feedback=json.dumps(feedback, indent=2),
        )
        if fallback:
            prompt += f"\n\nAdditional hint: {fallback}"
        if kb_context:
            prompt += f"\n\nCompany KB context:\n{kb_context}"

        logger.info("Sending retry analysis with feedback request to LLM...")
        try:
            response = self.llm.chat(system=SYSTEM_PROMPT, user=prompt)
            logger.info("Received retry analysis with feedback response from LLM.")
            logger.debug(f"LLM Retry Response (first 500 chars): {response[:500]}...")
        except Exception as e:
            logger.error(f"LLM retry analysis with feedback call failed: {str(e)}")
            return analysis

        try:
            result = json.loads(response)
            logger.info("Successfully parsed retry analysis response.")
            return result
        except json.JSONDecodeError:
            logger.warning("Retry LLM response is not direct JSON. Attempting bracket fallback...")
            start = response.find("{")
            end = response.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    result = json.loads(response[start:end])
                    logger.info("Successfully parsed retry analysis from fallback.")
                    return result
                except Exception as e:
                    logger.error(f"Retry bracket fallback parsing failed: {str(e)}")
            logger.error(f"LLM returned invalid JSON for retry: {response}")
            # If still failing, return original analysis unchanged
            return analysis
