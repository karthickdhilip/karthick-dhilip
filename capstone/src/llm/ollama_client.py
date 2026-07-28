from __future__ import annotations

from dataclasses import dataclass

DEFAULT_MODEL = "mistral"


@dataclass(frozen=True)
class LlmResponse:
    content: str
    model: str
    available: bool
    error: str | None = None


def chat(prompt: str, model: str = DEFAULT_MODEL, temperature: float = 0.0) -> LlmResponse:
    try:
        import ollama

        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": temperature},
        )
        return LlmResponse(content=response["message"]["content"], model=model, available=True)
    except Exception as exc:  # Ollama may be unavailable before the devcontainer model setup.
        return LlmResponse(content="", model=model, available=False, error=str(exc))
