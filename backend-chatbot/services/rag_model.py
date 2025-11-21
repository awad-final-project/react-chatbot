"""RAG model wrapper that handles retrieval and optional Gemini generation."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path
import json
import logging
import textwrap

from utils.gemini import GeminiContextualGenerator

logger = logging.getLogger(__name__)


class RAGModelWrapper:
    """Wrapper cho RAG Model"""

    def __init__(self, artifacts_dir: str) -> None:
        import faiss
        import pandas as pd
        from sentence_transformers import SentenceTransformer

        self.artifacts_dir = Path(artifacts_dir)

        # Load metadata
        with open(self.artifacts_dir / "metadata.json", 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)

        # Load model
        self.sentence_model = SentenceTransformer(self.metadata['model_name'])
        self.index = faiss.read_index(str(self.artifacts_dir / "faiss.index"))
        self.documents = pd.read_pickle(self.artifacts_dir / "documents.pkl")
        self.content_dir = Path("./content")
        self._file_cache: Dict[str, str] = {}
        self.context_generator = GeminiContextualGenerator()

        logger.info("✅ RAG Model loaded: %s chunks", self.metadata['num_chunks'])

    def _load_document_text(self, filename: str) -> str:
        if filename in self._file_cache:
            return self._file_cache[filename]
        file_path = self.content_dir / filename
        if not file_path.exists():
            logger.warning("Reference file not found: %s", file_path)
            self._file_cache[filename] = ""
            return ""
        text = file_path.read_text(encoding='utf-8')
        self._file_cache[filename] = text
        return text

    def _compute_line_range(self, filename: str, start_pos: int, chunk_text: str) -> Tuple[Optional[int], Optional[int]]:
        source_text = self._load_document_text(filename)
        if not source_text:
            return None, None
        start_index = start_pos if isinstance(start_pos, (int, float)) else None
        if start_index is None or start_index < 0 or start_index >= len(source_text):
            needle = chunk_text.strip()
            if not needle:
                return None, None
            start_index = source_text.lower().find(needle.lower())
            if start_index == -1:
                return None, None
        before = source_text[:int(start_index)]
        start_line = before.count('\n') + 1
        end_index = min(len(source_text), int(start_index) + len(chunk_text))
        selected = source_text[int(start_index):end_index]
        end_line = start_line + selected.count('\n')
        return start_line, end_line

    @staticmethod
    def _summarize_snippet(text: str, limit: int = 260) -> str:
        clean = " ".join(text.strip().split())
        return textwrap.shorten(clean, width=limit, placeholder="...")

    def _retrieve_references(self, text: str, top_k: int) -> List[Dict[str, Any]]:
        import numpy as np

        query_vector = self.sentence_model.encode([text])
        distances, indices = self.index.search(query_vector.astype('float32'), top_k)

        references: List[Dict[str, Any]] = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            doc = self.documents.iloc[idx]
            chunk_text = doc['text']
            start_line, end_line = self._compute_line_range(doc['filename'], doc.get('start_pos', 0), chunk_text)
            references.append({
                'rank': i + 1,
                'score': float(1 / (1 + distance)),
                'title': doc['title'],
                'filename': doc['filename'],
                'section': doc.get('section', doc['title']),
                'start_line': start_line,
                'end_line': end_line,
                'snippet': self._summarize_snippet(chunk_text),
                'context': chunk_text,
            })
        return references

    @staticmethod
    def _sanitize_references(references: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        sanitized: List[Dict[str, Any]] = []
        for ref in references:
            public = {k: v for k, v in ref.items() if k != 'context'}
            sanitized.append(public)
        return sanitized

    def _build_answer(self, references: List[Dict[str, Any]]) -> str:
        if not references:
            return "I could not find matching sections in the React documentation for that query."
        lines = ["Here is what the React docs highlight:"]
        for ref in references[:3]:
            location = ref['filename']
            if ref.get('start_line') and ref.get('end_line'):
                location = f"{location}, lines {ref['start_line']}–{ref['end_line']}"
            lines.append(f"- **{ref['title']}** ({location}) — {ref['snippet']}")
        lines.append("\nSee the references below for raw context excerpts.")
        return "\n".join(lines)

    def query(self, text: str, top_k: int = 5) -> Dict[str, Any]:
        references = self._retrieve_references(text, top_k)
        public_references = self._sanitize_references(references)
        response_text: Optional[str] = None
        generation_source = "extractive-summary"
        if self.context_generator.available:
            response_text = self.context_generator.generate(text, references)
            if response_text:
                generation_source = "gemini-grounded"
        if not response_text:
            response_text = self._build_answer(public_references)
        return {
            "model": "rag",
            "response": response_text,
            "references": public_references,
            "count": len(public_references),
            "generation_source": generation_source,
        }

    def get_references(self, text: str, top_k: int = 3) -> List[Dict[str, Any]]:
        return self._retrieve_references(text, top_k)
