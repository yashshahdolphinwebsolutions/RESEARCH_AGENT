import os
from typing import Optional


class LLMClient:
    """
    Unified LLM client supporting:
      - Google Gemini  (google-generativeai)
      - NVIDIA NIM     (OpenAI-compatible endpoint)
    Configured via LLM_PROVIDER env variable.
    """

    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "google").lower()

    def chat(self, system: str, user: str, temperature: float = 0.2) -> str:
        """Send a chat request and return the response string."""
        if self.provider == "google":
            return self._google_chat(system, user, temperature)
        elif self.provider == "nvidia":
            return self._nvidia_chat(system, user, temperature)
        else:
            raise ValueError(
                f"Unsupported LLM_PROVIDER: '{self.provider}'. "
                "Allowed values: google | nvidia"
            )

    # ── Google Gemini ─────────────────────────────────────────────────────────

    def _google_chat(self, system: str, user: str, temperature: float) -> str:
        import google.generativeai as genai

        api_key = os.getenv("GOOGLE_API_KEY", "")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY is not set in environment variables.")

        model_name = os.getenv("GOOGLE_MODEL", "gemini-1.5-flash")

        genai.configure(api_key=api_key)

        model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system,
            generation_config=genai.GenerationConfig(temperature=temperature),
        )

        response = model.generate_content(user)
        return response.text.strip()

    # ── NVIDIA NIM (OpenAI-compatible) ────────────────────────────────────────

    def _nvidia_chat(self, system: str, user: str, temperature: float) -> str:
        from openai import OpenAI

        api_key  = os.getenv("NVIDIA_API_KEY", "")
        base_url = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
        model    = os.getenv("NVIDIA_MODEL", "meta/llama-3.1-70b-instruct")

        if not api_key:
            raise ValueError("NVIDIA_API_KEY is not set in environment variables.")

        client = OpenAI(api_key=api_key, base_url=base_url)

        response = client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
        )
        return response.choices[0].message.content.strip()


# ── Module-level singleton factory ────────────────────────────────────────────

_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Return a cached LLM client instance."""
    global _client
    if _client is None:
        _client = LLMClient()
    return _client
