"""
Pretrain RAG Model for React Documentation
==========================================

Script này sẽ:
1. Load tất cả markdown files từ content/
2. Parse và chunk documents
3. Tạo embeddings bằng sentence-transformers
4. Build FAISS index
5. Lưu artifacts để backend sử dụng

Output:
- artifacts/embeddings.npy
- artifacts/faiss.index
- artifacts/documents.pkl
- artifacts/metadata.json
"""

import os
import json
import pickle
import re
from pathlib import Path
from typing import List, Dict
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
from datetime import datetime


class ReactDocsRAGPretrainer:
    """Pretrain RAG model từ React documentation"""
    
    def __init__(self, content_dir: str = "../../content"):
        self.content_dir = Path(content_dir)
        self.artifacts_dir = Path("./artifacts")
        self.artifacts_dir.mkdir(exist_ok=True)
        
        # Model config
        self.embedding_model_name = "all-MiniLM-L6-v2"
        self.chunk_size = 500  # characters per chunk
        self.chunk_overlap = 50
        self._heading_pattern = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)
        
    def load_markdown_files(self) -> List[Dict]:
        """Load tất cả markdown files"""
        print("📥 Loading markdown files...")
        documents = []
        
        for md_file in self.content_dir.glob("*.md"):
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
                documents.append({
                    'filename': md_file.name,
                    'title': md_file.stem.replace('-', ' ').title(),
                    'content': content,
                    'path': str(md_file)
                })
        
        print(f"✅ Loaded {len(documents)} documents")
        return documents
    
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        """Chia documents thành chunks nhỏ hơn"""
        print("✂️  Chunking documents...")
        chunks = []
        
        for doc in documents:
            content = doc['content']
            headings = [(m.start(), m.group(2).strip()) for m in self._heading_pattern.finditer(content)]
            heading_idx = 0
            
            # Simple chunking by character count
            for i in range(0, len(content), self.chunk_size - self.chunk_overlap):
                chunk_text = content[i:i + self.chunk_size]
                
                if len(chunk_text.strip()) < 50:  # Skip very short chunks
                    continue
                while heading_idx + 1 < len(headings) and headings[heading_idx + 1][0] <= i:
                    heading_idx += 1
                section_title = headings[heading_idx][1] if headings else doc['title']
                
                chunks.append({
                    'filename': doc['filename'],
                    'title': doc['title'],
                    'section': section_title,
                    'text': chunk_text,
                    'chunk_id': len(chunks),
                    'start_pos': i
                })
        
        print(f"✅ Created {len(chunks)} chunks")
        return chunks
    
    def create_embeddings(self, chunks: List[Dict]) -> np.ndarray:
        """Tạo embeddings cho tất cả chunks"""
        print(f"🔄 Creating embeddings with {self.embedding_model_name}...")
        
        model = SentenceTransformer(self.embedding_model_name)
        
        # Extract texts
        texts = [chunk['text'] for chunk in chunks]
        
        # Create embeddings
        embeddings = model.encode(
            texts,
            show_progress_bar=True,
            batch_size=32
        )
        
        print(f"✅ Created embeddings: {embeddings.shape}")
        return embeddings
    
    def build_faiss_index(self, embeddings: np.ndarray) -> faiss.Index:
        """Build FAISS index cho fast similarity search"""
        print("🔨 Building FAISS index...")
        
        dimension = embeddings.shape[1]
        
        # Use IndexFlatL2 for exact search
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings.astype('float32'))
        
        print(f"✅ FAISS index built: {index.ntotal} vectors")
        return index
    
    def save_artifacts(self, chunks: List[Dict], embeddings: np.ndarray, index: faiss.Index):
        """Lưu tất cả artifacts"""
        print("💾 Saving artifacts...")
        
        # Save embeddings
        np.save(self.artifacts_dir / "embeddings.npy", embeddings)
        print(f"  ✅ Saved embeddings.npy")
        
        # Save FAISS index
        faiss.write_index(index, str(self.artifacts_dir / "faiss.index"))
        print(f"  ✅ Saved faiss.index")
        
        # Save documents as DataFrame for easy access
        df = pd.DataFrame(chunks)
        df.to_pickle(self.artifacts_dir / "documents.pkl")
        print(f"  ✅ Saved documents.pkl")
        
        # Save metadata
        metadata = {
            'created_at': datetime.now().isoformat(),
            'model_name': self.embedding_model_name,
            'num_documents': len(set(c['filename'] for c in chunks)),
            'num_chunks': len(chunks),
            'embedding_dimension': embeddings.shape[1],
            'chunk_size': self.chunk_size,
            'chunk_overlap': self.chunk_overlap,
            'chunk_has_section': True,
            'version': '1.0'
        }
        
        with open(self.artifacts_dir / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"  ✅ Saved metadata.json")
        
        print(f"\n🎉 All artifacts saved to: {self.artifacts_dir}")
        print(f"📊 Total size: {sum(f.stat().st_size for f in self.artifacts_dir.glob('*')) / 1024 / 1024:.2f} MB")
    
    def run(self):
        """Chạy toàn bộ pretrain pipeline"""
        print("=" * 60)
        print("🚀 RAG Model Pretrain - React Documentation")
        print("=" * 60)
        
        # Step 1: Load documents
        documents = self.load_markdown_files()
        
        # Step 2: Chunk documents
        chunks = self.chunk_documents(documents)
        
        # Step 3: Create embeddings
        embeddings = self.create_embeddings(chunks)
        
        # Step 4: Build FAISS index
        index = self.build_faiss_index(embeddings)
        
        # Step 5: Save artifacts
        self.save_artifacts(chunks, embeddings, index)
        
        print("\n✅ Pretrain completed successfully!")
        print("\n📝 Next steps:")
        print("  1. Test with: python query.py")
        print("  2. Backend will auto-load from artifacts/")


if __name__ == "__main__":
    pretrainer = ReactDocsRAGPretrainer()
    pretrainer.run()
