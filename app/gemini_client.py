from google import genai
from google.genai import errors

from app.config import Settings, get_settings


class GeminiGenerationError(Exception):
    def __init__(self, user_message: str) -> None:
        super().__init__(user_message)
        self.user_message = user_message


class GeminiClient:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._client: genai.Client | None = None

    @property
    def configured(self) -> bool:
        return self.settings.gemini_ready

    @property
    def client(self) -> genai.Client | None:
        if not self.configured:
            return None
        if self._client is None:
            self._client = genai.Client(api_key=self.settings.gemini_api_key)
        return self._client

    def generate(self, prompt: str) -> str:
        if not self.configured:
            raise GeminiGenerationError(
                "Gemini is not configured. Add GEMINI_API_KEY to .env and retry. "
                "Retrieved evidence may still be available from search."
            )

        try:
            response = self.client.models.generate_content(
                model=self.settings.gemini_model,
                contents=prompt,
            )
        except errors.APIError as exc:
            message = str(exc)
            if "RESOURCE_EXHAUSTED" in message or "quota" in message.lower():
                raise GeminiGenerationError(
                    "Gemini quota is currently exhausted. The agent is showing a local "
                    "evidence-based fallback instead of a generated Gemini answer."
                ) from exc
            raise GeminiGenerationError(
                "Gemini API error. The agent is showing a local evidence-based fallback."
            ) from exc
        except Exception as exc:
            raise GeminiGenerationError(
                "Gemini request failed. The agent is showing a local evidence-based fallback."
            ) from exc

        return response.text or "Gemini returned an empty response."
