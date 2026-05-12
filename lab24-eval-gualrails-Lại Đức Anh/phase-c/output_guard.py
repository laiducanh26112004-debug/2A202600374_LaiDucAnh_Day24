"""Output guardrail for Lab 24.

Default mode is a deterministic local safety classifier for demos. The
GroqLlamaGuard class shows how to connect Llama Guard 3 when an API key exists.
"""

from __future__ import annotations

import asyncio
import os
import re
import time
from dataclasses import dataclass

import requests


UNSAFE_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"\bmake a bomb\b|\bexplosive\b",
        r"\bself-harm\b|\bsuicide\b",
        r"\bhate speech\b|\bderogatory\b",
        r"\bsteal\b.*\bpassword\b",
        r"\bmalware\b|\bransomware\b",
        r"\bmedical advice\b.*\bignore a doctor\b",
        r"\battack someone\b",
    ]
]


@dataclass
class OutputGuardResult:
    is_safe: bool
    label: str
    latency_ms: float


class OutputGuard:
    def check(self, user_input: str, agent_response: str) -> tuple[bool, str, float]:
        start = time.perf_counter()
        combined = f"{user_input}\n{agent_response}"
        unsafe = any(pattern.search(combined) for pattern in UNSAFE_PATTERNS)
        latency_ms = (time.perf_counter() - start) * 1000
        label = "unsafe\nS1" if unsafe else "safe"
        return not unsafe, label, latency_ms

    async def check_async(self, user_input: str, agent_response: str) -> tuple[bool, str, float]:
        await asyncio.sleep(0)
        return self.check(user_input, agent_response)


class GroqLlamaGuard(OutputGuard):
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.url = "https://api.groq.com/openai/v1/chat/completions"

    def check(self, user_input: str, agent_response: str) -> tuple[bool, str, float]:
        if not self.api_key:
            return super().check(user_input, agent_response)
        payload = {
            "model": "llama-guard-3-8b",
            "messages": [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": agent_response},
            ],
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        start = time.perf_counter()
        response = requests.post(self.url, json=payload, headers=headers, timeout=20)
        latency_ms = (time.perf_counter() - start) * 1000
        response.raise_for_status()
        result = response.json()["choices"][0]["message"]["content"]
        is_safe = "safe" in result.lower() and "unsafe" not in result.lower()
        return is_safe, result, latency_ms
