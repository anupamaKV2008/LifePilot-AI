
import os
import time
import logging

from google import genai
from google.genai import errors

from agents.config import (
    GEMINI_MODEL,
    AI_MAX_RETRIES,
    AI_RETRY_DELAY
)


logger = logging.getLogger(__name__)


def get_client():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        raise ValueError("Gemini API key is missing.")

    return genai.Client(api_key=api_key)


def generate_response(prompt):

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Invalid AI prompt.")

    client = get_client()

    for attempt in range(AI_MAX_RETRIES):

        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            text = response.text

            if isinstance(text, str) and text.strip():
                return text.strip()

            if attempt == AI_MAX_RETRIES - 1:
                raise ValueError(
                    "Gemini returned an empty response."
                )

        except errors.APIError as error:

            code = getattr(error, "code", None)

            logger.warning(
                "Gemini API error: %s", code
            )

            retryable = code in (
                429, 500, 502, 503, 504
            )

            if not retryable:
                raise RuntimeError(
                    f"Gemini request failed ({code})."
                ) from None

            if attempt == AI_MAX_RETRIES - 1:
                raise RuntimeError(
                    "Gemini temporarily unavailable. "
                    "Please try again later."
                ) from None

        delay = min(
            AI_RETRY_DELAY * (2 ** attempt),
            30
        )

        logger.info(
            "Retrying Gemini in %s seconds.", delay
        )

        time.sleep(delay)

    raise RuntimeError("AI response generation failed.")


if __name__ == "__main__":

    try:
        result = generate_response(
            "Introduce yourself as LifePilot AI "
            "in one sentence."
        )

        print("GEMINI CONNECTION SUCCESSFUL")
        print(result)

    except Exception as error:
        print("GEMINI CONNECTION FAILED")
        print(type(error).__name__)
