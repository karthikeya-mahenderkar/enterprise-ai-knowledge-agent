import sys
from pathlib import Path

from google import genai
from google.genai import errors

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import get_settings


def main() -> None:
    settings = get_settings()

    if not settings.use_gemini:
        print("Gemini is disabled. Set USE_GEMINI=true in .env to enable it.")
        return

    if not settings.gemini_api_key:
        print("Missing GEMINI_API_KEY. Copy .env.example to .env and add your key.")
        return

    client = genai.Client(api_key=settings.gemini_api_key)

    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents="Reply with one short sentence: Gemini is ready.",
        )
    except errors.APIError as exc:
        print(f"Gemini API error: {exc}")
        return

    print(response.text or "Gemini responded, but no text was returned.")


if __name__ == "__main__":
    main()
