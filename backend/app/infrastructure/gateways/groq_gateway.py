"""Adaptador de infraestructura para Groq API (OpenAI-compatible) sin hardcoding."""

import json
import re
from typing import Any, Dict

import httpx

from app.core.config import Settings
from app.core.exceptions import ExternalGatewayError
from app.domain.entities import AIInferenceOutput
from app.domain.ports import IAIAnalyzerGateway


def _extract_json_object(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    # Limpiar bloques ```json ... ``` si el modelo los devuelve
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
        return {"result": parsed}
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(cleaned[start : end + 1])
            except json.JSONDecodeError:
                pass
        return {"raw_response": cleaned}


class GroqAIGateway(IAIAnalyzerGateway):
    """Implementacion concreta de IAIAnalyzerGateway usando Groq API."""

    def __init__(self, settings: Settings):
        self._settings = settings

    async def analyze_json(self, system_prompt: str, user_prompt: str) -> AIInferenceOutput:
        url = f"{self._settings.GROQ_API_BASE_URL}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self._settings.GROQ_MODEL,
            "temperature": self._settings.GROQ_TEMPERATURE,
            "max_tokens": self._settings.GROQ_MAX_TOKENS,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=self._settings.GROQ_TIMEOUT_SECONDS) as client:
            try:
                resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                body = resp.json()
            except httpx.HTTPError as exc:
                raise ExternalGatewayError(f"Error invocando Groq AI API: {exc}") from exc

        choices = body.get("choices") or []
        if not choices:
            raise ExternalGatewayError("Groq AI API no devolvio ninguna respuesta en choices.")

        content = choices[0].get("message", {}).get("content", "")
        usage = body.get("usage") or {}

        return AIInferenceOutput(
            model_used=str(body.get("model", self._settings.GROQ_MODEL)),
            structured_response=_extract_json_object(content),
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            completion_tokens=int(usage.get("completion_tokens", 0)),
        )

