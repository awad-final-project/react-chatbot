"""Gemini helpers for contextual generation."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import os
import logging
import textwrap

logger = logging.getLogger(__name__)


class GeminiContextualGenerator:
    """Generate grounded answers using Gemini based on retrieved context."""

    def __init__(self) -> None:
        self.available = False
        self.client = None
        self.types = None
        self.model_name = os.getenv("RAG_GEMINI_MODEL", "gemini-2.0-flash")
        self.max_chunks = int(os.getenv("RAG_GEMINI_MAX_CHUNKS", "5"))
        self.max_chars = int(os.getenv("RAG_GEMINI_CHUNK_CHARS", "900"))
        self.temperature = float(os.getenv("RAG_GEMINI_TEMPERATURE", "0.3"))
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            logger.info("Gemini contextual generation disabled: GOOGLE_API_KEY not set.")
            return
        try:
            from google import genai
            from google.genai import types as genai_types

            self.client = genai.Client(api_key=api_key)
            self.types = genai_types
            self.available = True
            logger.info("✅ Gemini contextual generator ready (%s)", self.model_name)
        except Exception as exc:  # pragma: no cover - depends on external SDK
            logger.warning("⚠️ Gemini contextual generation disabled: %s", exc)

    def _trim_context(self, text: str) -> str:
        snippet = text.strip()
        if len(snippet) <= self.max_chars:
            return snippet
        trimmed = snippet[: self.max_chars].rsplit(" ", 1)[0]
        return trimmed.strip() + " ..."

    def _format_block(self, ref: Dict[str, Any], idx: int) -> str:
        location = ref['filename']
        if ref.get('start_line') and ref.get('end_line'):
            location = f"{location}, lines {ref['start_line']}–{ref['end_line']}"
        section = ref.get('section') or ref['title']
        return textwrap.dedent(
            f"""### Source {idx}
Title: {ref['title']}
Section: {section}
Location: {location}
Context:
{self._trim_context(ref.get('context', ''))}
"""
        ).strip()

    @staticmethod
    def _extract_text(response: Any) -> Optional[str]:
        text = getattr(response, "text", None)
        if text:
            return text.strip()
        candidates = getattr(response, "candidates", None) or []
        parts: List[str] = []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            if not content:
                continue
            for part in getattr(content, "parts", []) or []:
                value = getattr(part, "text", None)
                if value:
                    parts.append(value)
        if parts:
            return "\n".join(parts).strip()
        return None

    def generate(self, question: str, references: List[Dict[str, Any]]) -> Optional[str]:
        if not self.available or not references:
            return None
        context_blocks = [
            self._format_block(ref, idx)
            for idx, ref in enumerate(references[: self.max_chunks], start=1)
        ]
        context_text = "\n\n".join(context_blocks)
        prompt = textwrap.dedent(
            f"""You are a senior React documentation assistant. Answer the user by relying **only** on the context provided below.
- Mention the file or section when it strengthens the answer.
- If the answer is missing from the context, clearly say so.

Question: {question}

<context>
{context_text}
</context>

Answer:
"""
        ).strip()
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=self.types.GenerateContentConfig(
                    temperature=self.temperature,
                    top_p=0.9,
                    max_output_tokens=768,
                ),
            )
        except Exception as exc:  # pragma: no cover - depends on external SDK
            logger.error("Gemini contextual generation failed: %s", exc)
            return None
        return self._extract_text(response)
