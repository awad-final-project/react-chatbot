"""
Pretrain/Fine-tune Language Model
=================================

Script này sẽ:
1. Load markdown files và convert thành Q&A dataset
2. Fine-tune GPT-2 model trên React documentation
3. Save model weights để backend sử dụng

Output:
- artifacts/model/ (fine-tuned model)
- artifacts/tokenizer/
- artifacts/metadata.json

Note: Script này dùng GPT-2 small (124M params) để dễ train.
Nếu có GPU tốt, có thể dùng GPT-2 medium/large hoặc LLaMA.
"""

import argparse
import json
import os
import random
import re
import textwrap
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

import torch
from transformers import (
    DataCollatorForLanguageModeling,
    GPT2LMHeadModel,
    GPT2Tokenizer,
    TextDataset,
    Trainer,
    TrainingArguments,
)


class ReactDocsModelTrainer:
    """Fine-tune GPT-2 family models on React documentation Q&A pairs."""

    ADDITIONAL_SPECIAL_TOKENS = ["<|endofanswer|>"]

    def __init__(
        self,
        content_dir: str = "../../content",
        base_model: str = "gpt2-medium",
        max_length: int = 640,
        epochs: int = 4,
        batch_size: int = 1,
        accumulation_steps: int = 8,
        min_section_words: int = 60,
    ) -> None:
        self.content_dir = Path(content_dir)
        self.artifacts_dir = Path("./artifacts")
        self.artifacts_dir.mkdir(exist_ok=True)

        self.model_name = base_model
        self.max_length = max_length
        self.epochs = epochs
        self.batch_size = batch_size
        self.gradient_accumulation_steps = accumulation_steps
        self.min_section_words = min_section_words

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"🖥️  Device: {self.device}")
        print(f"🧠 Base model: {self.model_name}")
        
    def prepare_training_data(self) -> str:
        """Build instruction-style Q&A dataset from markdown files."""
        print("📝 Preparing instruction dataset...")

        md_files = sorted(self.content_dir.glob("*.md"))
        qa_samples: List[str] = []

        for md_file in md_files:
            with open(md_file, "r", encoding="utf-8") as f:
                content = f.read()

            doc_title = self._slug_to_title(md_file.stem)
            sections = self._split_sections(content)
            if not sections:
                sections = [(doc_title, content)]

            for heading, section_text in sections:
                cleaned = self._clean_section(section_text)
                if len(cleaned.split()) < self.min_section_words:
                    continue
                question = self._build_question(doc_title, heading)
                answer = self._truncate_answer(cleaned)
                qa_samples.append(self._format_sample(question, answer))

        random.shuffle(qa_samples)

        if not qa_samples:
            raise RuntimeError("No valid sections found to build training data.")

        training_file = self.artifacts_dir / "training_data.txt"
        with open(training_file, "w", encoding="utf-8") as f:
            f.write("\n".join(qa_samples))

        print(f"✅ Training data prepared: {len(qa_samples)} Q&A pairs")
        print(f"   File: {training_file}")
        return str(training_file)

    @staticmethod
    def _slug_to_title(slug: str) -> str:
        return slug.replace("-", " ").replace("_", " ").title()

    @staticmethod
    def _split_sections(content: str) -> List[Tuple[str, str]]:
        pattern = re.compile(r"^(#{2,4})\s+(.*)", re.MULTILINE)
        matches = list(pattern.finditer(content))
        sections: List[Tuple[str, str]] = []
        if not matches:
            return sections
        for idx, match in enumerate(matches):
            start = match.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
            section_body = content[start:end].strip()
            sections.append((match.group(2).strip(), section_body))
        return sections

    @staticmethod
    def _clean_section(text: str) -> str:
        no_code = re.sub(r"```[\s\S]*?```", " ", text)
        no_inline = re.sub(r"`([^`]+)`", r"\1", no_code)
        collapsed = re.sub(r"\s+", " ", no_inline)
        return collapsed.strip()

    def _build_question(self, doc_title: str, heading: str) -> str:
        target = heading or doc_title
        normalized = target.strip().rstrip("?.")
        lower = normalized.lower()
        interrogatives = ("what", "how", "why", "when", "where", "explain", "describe")
        if lower.startswith(interrogatives):
            question = normalized
        else:
            if lower.startswith("using") or lower.startswith("handling"):
                question = f"How does {normalized} work in React?"
            else:
                question = f"Explain {normalized} in React."
        if not question.endswith("?"):
            question = question + "?"
        return question

    def _truncate_answer(self, text: str, max_chars: int = 1600) -> str:
        if len(text) <= max_chars:
            return text
        truncated = text[:max_chars].rsplit(" ", 1)[0]
        return truncated.strip()

    def _format_sample(self, question: str, answer: str) -> str:
        template = textwrap.dedent(
            f"""### Question:
{question}

### Answer:
{answer}
{self.ADDITIONAL_SPECIAL_TOKENS[0]}
"""
        )
        return template.strip()
    
    def load_model_and_tokenizer(self):
        """Load pretrained model và tokenizer"""
        print(f"📦 Loading {self.model_name}...")
        
        self.tokenizer = GPT2Tokenizer.from_pretrained(self.model_name)
        self.model = GPT2LMHeadModel.from_pretrained(self.model_name)

        added_tokens = self.tokenizer.add_special_tokens(
            {
                "pad_token": self.tokenizer.eos_token,
                "additional_special_tokens": self.ADDITIONAL_SPECIAL_TOKENS,
            }
        )
        if added_tokens > 0:
            self.model.resize_token_embeddings(len(self.tokenizer))
        
        print(f"✅ Model loaded: {sum(p.numel() for p in self.model.parameters())/1e6:.1f}M parameters")
    
    def create_dataset(self, training_file: str):
        """Create training dataset"""
        print("🔨 Creating dataset...")
        
        dataset = TextDataset(
            tokenizer=self.tokenizer,
            file_path=training_file,
            block_size=self.max_length
        )
        
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False  # Causal LM, not masked LM
        )
        
        print(f"✅ Dataset created: {len(dataset)} examples")
        return dataset, data_collator
    
    def train(self, dataset, data_collator):
        """Train the model"""
        print("🚀 Starting training...")
        
        
        training_args = TrainingArguments(
            output_dir=str(self.artifacts_dir / "checkpoints"),
            overwrite_output_dir=True,
            num_train_epochs=self.epochs,
            per_device_train_batch_size=self.batch_size,
            gradient_accumulation_steps=self.gradient_accumulation_steps,
            save_steps=500,
            save_total_limit=2,
            logging_steps=50,
            learning_rate=4e-5,
            warmup_steps=200,
            fp16=self.device == "cuda",
            gradient_checkpointing=True,
            optim="adamw_torch",
            dataloader_num_workers=0,
            report_to="none",
            lr_scheduler_type="cosine_with_restarts",
        )
        
        trainer = Trainer(
            model=self.model,
            args=training_args,
            data_collator=data_collator,
            train_dataset=dataset
        )
        
        trainer.train()
        
        print("✅ Training completed!")
        return trainer
    
    def save_model(self):
        """Save fine-tuned model"""
        print("💾 Saving model...")
        
        model_dir = self.artifacts_dir / "model"
        tokenizer_dir = self.artifacts_dir / "tokenizer"
        
        self.model.save_pretrained(model_dir)
        self.tokenizer.save_pretrained(tokenizer_dir)
        
        print(f"  ✅ Model saved to: {model_dir}")
        print(f"  ✅ Tokenizer saved to: {tokenizer_dir}")
        
        # Save metadata
        metadata = {
            "created_at": datetime.now().isoformat(),
            "base_model": self.model_name,
            "num_parameters": int(sum(p.numel() for p in self.model.parameters())),
            "max_length": self.max_length,
            "device": self.device,
            "version": "2.0",
            "epochs": self.epochs,
            "batch_size": self.batch_size,
            "gradient_accumulation_steps": self.gradient_accumulation_steps,
            "special_tokens": self.ADDITIONAL_SPECIAL_TOKENS,
        }
        
        with open(self.artifacts_dir / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"  ✅ Metadata saved")
        print(f"\n📊 Total size: {sum(f.stat().st_size for f in self.artifacts_dir.rglob('*') if f.is_file()) / 1024 / 1024:.2f} MB")
    
    def run(self):
        """Chạy toàn bộ training pipeline"""
        print("=" * 60)
        print("🚀 Fine-tune GPT-2 on React Documentation")
        print("=" * 60)
        
        # Step 1: Prepare data
        training_file = self.prepare_training_data()
        
        # Step 2: Load model
        self.load_model_and_tokenizer()
        
        # Step 3: Create dataset
        dataset, data_collator = self.create_dataset(training_file)
        
        # Step 4: Train
        self.train(dataset, data_collator)
        
        # Step 5: Save model
        self.save_model()
        
        print("\n✅ Training completed successfully!")
        print("\n📝 Next steps:")
        print("  1. Test with: python query.py")
        print("  2. Backend will auto-load from artifacts/")
        print("\n⚠️  Note: Training quality depends on:")
        print("  - Number of epochs (default: 3)")
        print("  - Dataset size (React docs)")
        print("  - Base model size (using gpt2)")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fine-tune GPT-2 family on React docs")
    parser.add_argument("--content-dir", default="../../content", help="Path to markdown docs")
    parser.add_argument("--base-model", default=os.getenv("TRAINED_BASE_MODEL", "gpt2-medium"))
    parser.add_argument("--max-length", type=int, default=640)
    parser.add_argument("--epochs", type=int, default=4)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--grad-accumulation", type=int, default=8)
    parser.add_argument("--min-section-words", type=int, default=60)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    try:
        trainer = ReactDocsModelTrainer(
            content_dir=args.content_dir,
            base_model=args.base_model,
            max_length=args.max_length,
            epochs=args.epochs,
            batch_size=args.batch_size,
            accumulation_steps=args.grad_accumulation,
            min_section_words=args.min_section_words,
        )
        trainer.run()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Make sure:")
        print("   1. You have enough disk space (~1.5GB for gpt2-medium)")
        print("   2. Content directory exists")
        print("   3. PyTorch + Transformers are installed correctly")
