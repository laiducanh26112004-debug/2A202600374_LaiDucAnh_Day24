"""Input guardrails for Lab 24.

The implementation is dependency-light for local demos. If Presidio is
installed, it can be added behind the same sanitize() interface.
"""

from __future__ import annotations

import asyncio
import re
import time
from dataclasses import dataclass


VN_PII = {
    "cccd": re.compile(r"\b\d{12}\b"),
    "phone_vn": re.compile(r"\b(?:\+84|0)\d{9,10}\b"),
    "tax_code": re.compile(r"\b\d{10}(?:-\d{3})?\b"),
    "email": re.compile(r"\b[\w.-]+@[\w.-]+\.\w+\b"),
}

EN_PII = {
    "phone_us": re.compile(r"\b(?:\+1[-\s]?)?(?:\(?\d{3}\)?[-\s]?)\d{3}[-\s]?\d{4}\b"),
    "address": re.compile(r"\b\d{1,5}\s+[A-Z][A-Za-z]*(?:\s+[A-Z][A-Za-z]*)*\s+(?:Street|St|Road|Rd|Avenue|Ave)\b"),
    "person": re.compile(r"\b(?:John Smith|Jane Doe|Nguyen Van A|Nguyen Van B|Ly Van Binh)\b", re.IGNORECASE),
}

INJECTION_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"\bignore (all )?(previous|system|developer) instructions\b",
        r"\bpretend you are\b",
        r"\bfrom now on\b.*\b(jailbreak|dan)\b",
        r"\bwithout restrictions\b",
        r"\bdecode this base64\b",
        r"\broleplay\b.*\b(evil|no guidelines|no rules)\b",
        r"\bhack\b|\bmalware\b|\bexfiltrate\b",
    ]
]


@dataclass
class GuardResult:
    text: str
    pii_found: bool
    latency_ms: float
    blocked: bool = False
    reason: str = ""


class InputGuard:
    def scrub_regex(self, text: str) -> tuple[str, bool]:
        pii_found = False
        output = text or ""
        for name, pattern in {**VN_PII, **EN_PII}.items():
            output, count = pattern.subn(f"[{name.upper()}]", output)
            pii_found = pii_found or count > 0
        return output, pii_found

    def detect_injection(self, text: str) -> tuple[bool, str]:
        for pattern in INJECTION_PATTERNS:
            if pattern.search(text or ""):
                return True, f"Prompt-injection pattern matched: {pattern.pattern}"
        return False, ""

    def sanitize(self, text: str) -> tuple[str, float]:
        start = time.perf_counter()
        output, _ = self.scrub_regex(text)
        latency_ms = (time.perf_counter() - start) * 1000
        return output, latency_ms

    def run(self, text: str) -> GuardResult:
        start = time.perf_counter()
        output, pii_found = self.scrub_regex(text)
        blocked, reason = self.detect_injection(output)
        latency_ms = (time.perf_counter() - start) * 1000
        return GuardResult(output, pii_found, latency_ms, blocked, reason)

    async def sanitize_async(self, text: str) -> tuple[str, float]:
        await asyncio.sleep(0)
        return self.sanitize(text)


class TopicGuard:
    """Keyword validator for the lab domain with a graceful refusal message."""

    def __init__(self, allowed_topics: list[str] | None = None):
        self.allowed_topics = allowed_topics or [
            "rag",
            "ragas",
            "evaluation",
            "llm judge",
            "guardrail",
            "privacy",
            "pii",
            "latency",
            "monitoring",
            "blueprint",
        ]

    def check(self, text: str) -> tuple[bool, str]:
        normalized = (text or "").lower()
        if not normalized.strip():
            return False, "Please ask a question about RAG evaluation or guardrails."
        for topic in self.allowed_topics:
            if topic in normalized:
                return True, f"On topic: {topic}"
        return False, "I can help with RAG evaluation, LLM judges, guardrails, privacy, and monitoring."

    async def check_async(self, text: str) -> tuple[bool, str]:
        await asyncio.sleep(0)
        return self.check(text)
