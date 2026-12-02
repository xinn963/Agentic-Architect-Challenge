import os
import requests

from dotenv import load_dotenv
from google import genai

load_dotenv()


def ask_gemini(prompt):
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.1-flash-lite"
    )

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    return response.text

def ask_groq(prompt):

    api_key = os.getenv("GROQ_API_KEY")

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    )

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing")

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "reasoning_effort": "low",
            "max_completion_tokens": 2048
        },
        timeout=(5, 60)
    )

    response.raise_for_status()

    result = response.json()

    content = result["choices"][0]["message"]["content"]

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Groq returned an empty response")

    return content


def ask_ai(prompt):

    provider = os.getenv(
        "AI_PROVIDER", "gemini"
    ).strip().lower()

    if provider == "groq":
        return ask_groq(prompt)

    elif provider == "gemini":
        return ask_gemini(prompt)

    raise ValueError("Unsupported AI provider")