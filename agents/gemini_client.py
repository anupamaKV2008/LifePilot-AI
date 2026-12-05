import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import errors

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    return genai.Client(api_key=api_key)


def generate_response(prompt):

    client = get_client()

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    max_attempts = 3

    for attempt in range(max_attempts):

        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        except errors.APIError as error:

            code = getattr(error, "code", None)

            print(f"Gemini API error: {code}")

            retryable = code in (429, 500, 502, 503, 504)

            if not retryable or attempt == max_attempts - 1:
                raise

            delay = 5 * (2 ** attempt)

            print(f"Retrying in {delay} seconds...")
            time.sleep(delay)


if __name__ == "__main__":

    try:
        result = generate_response(
            "Introduce yourself as LifePilot AI in one sentence."
        )

        print("GEMINI CONNECTION SUCCESSFUL")
        print(result)

    except Exception as error:
        print("GEMINI CONNECTION FAILED")
        print(error)