import random
import time
import requests
from src.config import CHAT_MODEL, GROQ_API_KEY, GROQ_URL

GROQ_FALLBACK_MODELS = [
    "openai/gpt-oss-20b",
]

def _call_groq_model(
    model_name: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> requests.Response:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model_name,
        "temperature": temperature if temperature > 0 else 0.01,
        "reasoning_effort": "low",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    return requests.post(GROQ_URL, headers=headers, json=payload, timeout=30)

def generate_answer(
    system_prompt: str,
    user_prompt: str,
    model: str = CHAT_MODEL,
    temperature: float = 0.1,
    num_ctx: int = 4096,  # kept for compatibility; Groq ignores num_ctx
) -> str:
    models_to_try = list(dict.fromkeys([model, *GROQ_FALLBACK_MODELS]))
    last_error = ""

    for current_model in models_to_try:
        for attempt in range(2):
            resp = _call_groq_model(
                current_model, system_prompt, user_prompt, temperature
            )

            if resp.status_code == 200:
                return resp.json()["choices"][0]["message"]["content"]

            last_error = f"[{current_model}] {resp.status_code}: {resp.text}"

            if resp.status_code in (429, 503) and attempt == 0:
                wait = 1.0 + random.uniform(0.3, 1.0)
                print(
                    f"[Groq {resp.status_code}] {current_model} busy — retrying in {wait:.1f}s"
                )
                time.sleep(wait)
                continue

            if resp.status_code in (429, 503):
                print(f"[Groq Fallback] Switching away from {current_model}...")
                break

            raise RuntimeError(f"Groq error {last_error}")

    raise RuntimeError(f"All Groq models unavailable. Last error: {last_error}")
