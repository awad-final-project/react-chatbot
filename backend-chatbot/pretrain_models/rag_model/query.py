"""
Query RAG Model
===============

Script để test query RAG model sau khi pretrain.
"""

import os
import sys
import json
import textwrap
from pathlib import Path
import faiss
from sentence_transformers import SentenceTransformer
import pandas as pd


class GeminiGroundedGenerator:
    """Generate answers với Gemini dựa trên context đã retrieve."""

    def __init__(self):
        self.model_name = os.getenv("RAG_GEMINI_MODEL", "gemini-2.0-flash")
        self.max_chunks = int(os.getenv("RAG_GEMINI_MAX_CHUNKS", "5"))
        self.max_chars = int(os.getenv("RAG_GEMINI_CHUNK_CHARS", "900"))
        self.temperature = float(os.getenv("RAG_GEMINI_TEMPERATURE", "0.3"))
        self._client = None
        self._types = None
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            self.available = False
            return
        try:
            from google import genai
            from google.genai import types as genai_types
            self._client = genai.Client(api_key=api_key)
            self._types = genai_types
            self.available = True
        except Exception as exc:
            print(f"⚠️ Không thể khởi tạo Gemini client: {exc}")
            self.available = False

    def _trim_context(self, text: str) -> str:
        snippet = text.strip()
        if len(snippet) <= self.max_chars:
            return snippet
        trimmed = snippet[: self.max_chars].rsplit(" ", 1)[0]
        return trimmed.strip() + " ..."

    def generate(self, question: str, references: list) -> str:
        if not self.available or not references:
            return ""
        context_blocks = []
        for idx, ref in enumerate(references[: self.max_chunks], start=1):
            section = ref.get('section') or ref['title']
            context_blocks.append(
                textwrap.dedent(
                    f"""### Source {idx}
Title: {ref['title']}
Section: {section}
File: {ref['filename']}
Context:
{self._trim_context(ref['full_text'])}
"""
                ).strip()
            )
        context_text = "\n\n".join(context_blocks)
        user_prompt = textwrap.dedent(
            f"""You are a React documentation assistant. Answer the question by relying **only** on the provided context excerpts.
- Cite the section/file name when possible.
- If the answer is not in the context, explicitly state that the context does not contain it.

Question: {question}

<context>
{context_text}
</context>

Answer:
"""
        ).strip()
        try:
            response = self._client.models.generate_content(
                model=self.model_name,
                contents=user_prompt,
                config=self._types.GenerateContentConfig(
                    temperature=self.temperature,
                    top_p=0.9,
                    max_output_tokens=768,
                )
            )
        except Exception as exc:
            print(f"⚠️ Gemini generate_content error: {exc}")
            return ""
        text = getattr(response, "text", None)
        if text:
            return text.strip()
        candidates = getattr(response, "candidates", None) or []
        parts = []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            if not content:
                continue
            for part in getattr(content, "parts", []) or []:
                value = getattr(part, "text", None)
                if value:
                    parts.append(value)
        return "\n".join(parts).strip()


class RAGQueryEngine:
    """Query engine cho RAG model"""
    
    def __init__(self, artifacts_dir: str = "./artifacts"):
        self.artifacts_dir = Path(artifacts_dir)
        
        # Load metadata
        with open(self.artifacts_dir / "metadata.json", 'r') as f:
            self.metadata = json.load(f)
        
        print(f"📦 Loading RAG model...")
        print(f"   Model: {self.metadata['model_name']}")
        print(f"   Chunks: {self.metadata['num_chunks']}")
        
        # Load sentence transformer
        self.model = SentenceTransformer(self.metadata['model_name'])
        
        # Load FAISS index
        self.index = faiss.read_index(str(self.artifacts_dir / "faiss.index"))
        
        # Load documents
        self.documents = pd.read_pickle(self.artifacts_dir / "documents.pkl")
        
        print(f"✅ Model loaded successfully!")
        self.context_generator = GeminiGroundedGenerator()
    
    def search(self, query: str, top_k: int = 5) -> list:
        """Search for relevant chunks"""
        # Encode query
        query_vector = self.model.encode([query])
        
        # Search in FAISS
        distances, indices = self.index.search(
            query_vector.astype('float32'), 
            top_k
        )
        
        # Format results
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            doc = self.documents.iloc[idx]
            results.append({
                'rank': i + 1,
                'score': float(1 / (1 + distance)),  # Convert distance to similarity
                'title': doc['title'],
                'filename': doc['filename'],
                'section': doc.get('section', doc['title']),
                'text': doc['text'][:300] + "..." if len(doc['text']) > 300 else doc['text'],
                'full_text': doc['text']
            })
        
        return results
    
    def query(self, query: str, top_k: int = 3):
        """Query và hiển thị kết quả"""
        print(f"\n🔍 Query: '{query}'")
        print("-" * 60)
        
        results = self.search(query, top_k)
        
        for result in results:
            print(f"\n{result['rank']}. {result['title']} (Score: {result['score']:.3f})")
            print(f"   File: {result['filename']}")
            print(f"   Text: {result['text']}")

        answer = self.context_generator.generate(query, results)
        if answer:
            print("\n🤖 Gemini Grounded Answer:")
            print(textwrap.indent(answer, prefix="   "))
        elif self.context_generator.available:
            print("\n⚠️ Gemini không trả về nội dung.")
        else:
            print("\nℹ️ Thiết lập GOOGLE_API_KEY để nhận được câu trả lời tổng hợp từ Gemini.")
        
        return results


def main():
    """Main function"""
    # Initialize query engine
    engine = RAGQueryEngine()
    
    # Check if query provided via command line
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        engine.query(query)
    else:
        # Interactive mode
        print("\n" + "=" * 60)
        print("RAG Query Engine - Interactive Mode")
        print("=" * 60)
        print("Type your questions about React. Type 'exit' to quit.\n")
        
        while True:
            try:
                query = input("📝 Your question: ").strip()
                
                if query.lower() in ['exit', 'quit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if not query:
                    continue
                
                engine.query(query)
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
