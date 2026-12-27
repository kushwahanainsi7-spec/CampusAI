"""Local Ollama REST client with clear error handling and deterministic settings."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import requests


class OllamaConnectionError(RuntimeError):
    """Raised when the local Ollama server is unreachable."""


class OllamaModelMissingError(RuntimeError):
    """Raised when the requested local model is not pulled in Ollama."""


@dataclass
class LLMResponse:
    text: str
    prompt_eval_count: int = 0
    eval_count: int = 0
    total_duration_s: float = 0.0


class LocalOllamaClient:
    """Client for strictly local Ollama inference (no cloud fallback)."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2.5:1.5b",
        temperature: float = 0.0,
        seed: int = 42,
        num_ctx: int = 4096,
        num_predict: int = 256,
        timeout_s: int = 120,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.seed = seed
        self.num_ctx = num_ctx
        self.num_predict = num_predict
        self.timeout_s = timeout_s

    def check_health(self) -> Tuple[bool, bool, str]:
        """Return (server_running, model_available, status_message)."""
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=5)
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.RequestException:
            return (
                False,
                False,
                f"Ollama is not running at {self.base_url}. Start Ollama and try again.",
            )

        models = [m.get("name", "") for m in data.get("models", [])]
        target = self.model.lower()
        found = any(
            name.lower() == target or name.lower() == f"{target}:latest"
            for name in models
        )
        if not found:
            return (
                True,
                False,
                f"Model '{self.model}' is missing. Run: ollama pull {self.model}",
            )
        return True, True, f"Ready ({self.model})"

    def chat(self, messages: List[Dict[str, str]], max_tokens: Optional[int] = None) -> LLMResponse:
        """Send a non-streaming chat request to local Ollama."""
        running, has_model, msg = self.check_health()
        if not running:
            raise OllamaConnectionError(msg)
        if not has_model:
            raise OllamaModelMissingError(msg)

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "keep_alive": "15m",
            "options": {
                "temperature": self.temperature,
                "seed": self.seed,
                "num_ctx": self.num_ctx,
                "num_predict": max_tokens if max_tokens is not None else self.num_predict,
                "top_p": 1.0,
                "repeat_penalty": 1.05,
            },
        }
        try:
            resp = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout_s,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.ConnectionError as exc:
            raise OllamaConnectionError(
                f"Lost connection to local Ollama at {self.base_url}."
            ) from exc
        except requests.exceptions.Timeout as exc:
            raise RuntimeError(
                f"Local model timed out after {self.timeout_s}s."
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise RuntimeError(f"Ollama API error: {exc}") from exc

        text = (data.get("message") or {}).get("content", "").strip()
        total_ns = data.get("total_duration") or 0
        return LLMResponse(
            text=text,
            prompt_eval_count=int(data.get("prompt_eval_count") or 0),
            eval_count=int(data.get("eval_count") or 0),
            total_duration_s=round(total_ns / 1e9, 3),
        )

    def warmup(self) -> float:
        """Warm up the model in memory before timed evaluation runs."""
        import time

        t0 = time.perf_counter()
        self.chat(
            [{"role": "user", "content": "Reply with OK only."}],
            max_tokens=8,
        )
        return round(time.perf_counter() - t0, 3)
