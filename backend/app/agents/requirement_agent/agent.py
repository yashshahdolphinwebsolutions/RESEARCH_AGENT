import json
from app.services.chromadb_service.service import ChromaDBService
from app.utils.llm_utils import get_llm_client


SYSTEM_PROMPT = """You are an expert software requirements analyst.
Analyze the provided text and extract ALL requirements in structured JSON.
Always return valid JSON only — no markdown, no extra text."""

ANALYSIS_PROMPT = """Analyze the following project requirements and return structured JSON with these exact keys:
- project_type: string
- project_name: string (infer if not stated)
- business_requirements: list of strings
- functional_requirements: list of strings
- non_functional_requirements: list of strings
- frontend: string or null
- backend: string or null
- database: string or null
- cloud: string or null
- third_party_integrations: list of strings
- authentication_strategy: string or null
- payment_gateway: string or null
- missing_information: list of strings
- ambiguities: list of strings
- dependencies: list of strings
- security_requirements: list of strings
- scalability_concerns: list of strings
- compliance_requirements: list of strings

Requirements Text:
{text}

Additional context from company knowledge base:
{kb_context}

Return ONLY valid JSON."""


from app.utils.logger_config import setup_logger

logger = setup_logger("requirement_agent", "requirement_agent.log")


class RequirementAgent:
    """
    Phase 1 agent: Extracts structured requirements from raw text.
    Uses ChromaDB for company-specific context enrichment.
    """

    def __init__(self):
        self.llm = get_llm_client()
        self.chromadb = ChromaDBService()

    def analyze(self, raw_text: str) -> dict:
        """Analyze raw text and return structured requirements dict."""
        logger.info("Starting requirement analysis...")
        logger.debug(f"Input text (length: {len(raw_text)}): {raw_text[:200]}...")

        # Retrieve relevant company knowledge
        try:
            kb_results = self.chromadb.query(raw_text, n_results=5)
            logger.info(f"ChromaDB returned {len(kb_results) if kb_results else 0} relevant context documents.")
        except Exception as e:
            logger.error(f"ChromaDB query failed: {str(e)}")
            kb_results = []

        kb_context = "\n".join(kb_results) if kb_results else "No additional context available."

        prompt = ANALYSIS_PROMPT.format(text=raw_text, kb_context=kb_context)

        logger.info("Sending requirement analysis request to LLM...")
        try:
            response = self.llm.chat(
                system=SYSTEM_PROMPT,
                user=prompt,
            )
            logger.info("Received LLM response successfully.")
            logger.debug(f"LLM Response (first 500 chars): {response[:500]}...")
        except Exception as e:
            logger.error(f"LLM chat call failed: {str(e)}")
            raise e

        try:
            result = json.loads(response)
            logger.info("Successfully parsed LLM response as JSON.")
            return result
        except json.JSONDecodeError:
            logger.warning("LLM response is not direct JSON. Attempting fallback bracket extraction...")
            start = response.find("{")
            end = response.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    result = json.loads(response[start:end])
                    logger.info("Successfully parsed extracted JSON from fallback.")
                    return result
                except Exception as e:
                    logger.error(f"Bracket fallback extraction parsing failed: {str(e)}")
            logger.error(f"LLM returned invalid JSON: {response}")
            raise ValueError(f"LLM returned invalid JSON: {response[:200]}")

    def check_industry_scope(self, raw_text: str) -> dict:
        """
        Check if the requirement text is related to the software/IT industry.
        Returns a dict: {"is_software_project": bool, "rejection_reason": str or None}
        """
        system_prompt = (
            "You are an expert project triage agent.\n"
            "Determine if the provided requirements are related to the software development or software/IT industry.\n"
            "Software development projects include: web applications, mobile apps, SaaS, cloud software, custom database systems, software integrations, API developments, software agents, etc.\n"
            "Projects that are NOT software development include: civil engineering, building houses, building physical roads, IoT hardware manufacturing, mechanical engineering, agriculture, etc. Note: IoT hardware/firmware projects that are not focused on software application layer development should also be classified as out of scope.\n"
            "Always return valid JSON only — no markdown, no extra text."
        )
        user_prompt = (
            "Analyze the following requirements and determine if it is a software/IT development project. "
            "If it is not, provide a polite explanation of why we cannot proceed.\n\n"
            f"Requirements Text:\n{raw_text}\n\n"
            "Respond in the following JSON format:\n"
            "{\n"
            '  "is_software_project": true/false,\n'
            '  "rejection_reason": "A polite explanation of why we cannot proceed (only if is_software_project is false), otherwise null"\n'
            "}"
        )
        try:
            logger.info("Starting industry scope check...")
            response = self.llm.chat(system=system_prompt, user=user_prompt)
            # parse JSON
            import json
            try:
                result = json.loads(response)
            except json.JSONDecodeError:
                start = response.find("{")
                end = response.rfind("}") + 1
                if start != -1 and end > start:
                    result = json.loads(response[start:end])
                else:
                    raise ValueError("Invalid JSON format from LLM")
            
            is_sw = bool(result.get("is_software_project", True))
            reason = result.get("rejection_reason")
            logger.info(f"Industry scope check finished: is_software_project={is_sw}, reason={reason}")
            return {
                "is_software_project": is_sw,
                "rejection_reason": reason,
            }
        except Exception as e:
            # Fallback to true if LLM classification fails
            logger.error(f"Industry scope classification failed: {str(e)}")
            return {"is_software_project": True, "rejection_reason": None}
