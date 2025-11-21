"""Wrapper for the fine-tuned GPT-2 model."""

from __future__ import annotations

from typing import Dict
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class TrainedModelWrapper:
    """Wrapper cho Trained Model"""

    def __init__(self, artifacts_dir: str) -> None:
        import torch
        from transformers import GPT2LMHeadModel, GPT2Tokenizer

        self.artifacts_dir = Path(artifacts_dir)

        # Load metadata
        with open(self.artifacts_dir / "metadata.json", 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)

        # Load model
        model_dir = self.artifacts_dir / "model"
        tokenizer_dir = self.artifacts_dir / "tokenizer"

        self.tokenizer = GPT2Tokenizer.from_pretrained(tokenizer_dir)
        self.model = GPT2LMHeadModel.from_pretrained(model_dir)

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        self.model.eval()

        logger.info("✅ Trained Model loaded: %s on %s", self.metadata['base_model'], self.device)

    def query(self, text: str, max_length: int = 200) -> Dict[str, str]:
        import torch

        prompt = f"Question: {text}\nAnswer:"

        inputs = self.tokenizer.encode(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=512,
        ).to(self.device)

        with torch.no_grad():
            outputs = self.model.generate(
                inputs,
                max_length=len(inputs[0]) + max_length,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                num_return_sequences=1,
            )

        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        response = response[len(prompt):].strip()

        return {
            "model": "trained",
            "response": response,
            "base_model": self.metadata['base_model'],
        }
