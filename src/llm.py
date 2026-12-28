import ollama
from src.config import CHAT_MODEL, OLLAMA

client = ollama.Client(host=OLLAMA)


def generate_answer(
    system_prompt: str,
    user_prompt: str,
    model: str = CHAT_MODEL,
    temperature: float = 0.1,
    num_ctx: int = 4096,
) -> str:
    """Sends the grounded prompt to Ollama and returns the assistant's text reply."""
    response = client.chat(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        options={
            "temperature": temperature,
            "num_ctx": num_ctx,
        },
    )
    return response.message.content.strip()
