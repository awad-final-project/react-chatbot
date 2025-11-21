"""
Query Trained Model
==================

Script để test query trained model sau khi fine-tune.
"""

import sys
import json
from pathlib import Path
import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer


class TrainedModelQueryEngine:
    """Query engine cho trained model"""

    END_TOKEN = "<|endofanswer|>"
    
    def __init__(self, artifacts_dir: str = "./artifacts"):
        self.artifacts_dir = Path(artifacts_dir)
        
        # Load metadata
        with open(self.artifacts_dir / "metadata.json", 'r') as f:
            self.metadata = json.load(f)
        
        print(f"📦 Loading trained model...")
        print(f"   Base model: {self.metadata['base_model']}")
        print(f"   Parameters: {self.metadata['num_parameters']/1e6:.1f}M")
        
        # Load model and tokenizer
        model_dir = self.artifacts_dir / "model"
        tokenizer_dir = self.artifacts_dir / "tokenizer"
        
        self.tokenizer = GPT2Tokenizer.from_pretrained(tokenizer_dir)
        self.model = GPT2LMHeadModel.from_pretrained(model_dir)
        
        # Set device
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        self.model.eval()
        
        print(f"   Device: {self.device}")
        print(f"✅ Model loaded successfully!")
    
    def generate(self, prompt: str, max_length: int = 200, temperature: float = 0.7):
        """Generate response from model"""
        # Encode prompt
        inputs = self.tokenizer.encode(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=512
        ).to(self.device)
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                inputs,
                max_length=len(inputs[0]) + max_length,
                temperature=temperature,
                top_p=0.9,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                num_return_sequences=1
            )
        
        # Decode
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Remove prompt from response
        response = response[len(prompt):].strip()
        
        return response
    
    def query(self, query: str):
        """Query và hiển thị kết quả"""
        print(f"\n🔍 Query: '{query}'")
        print("-" * 60)
        
        # Format prompt for better results
        prompt = f"### Question:\n{query}\n\n### Answer:\n"
        
        try:
            response = self.generate(prompt)
            clean = response.split(self.END_TOKEN)[0].strip()
            print(f"\n💬 Response:\n{clean}")
            return clean
        except Exception as e:
            print(f"❌ Error: {e}")
            return None


def main():
    """Main function"""
    # Initialize query engine
    try:
        engine = TrainedModelQueryEngine()
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        print("\n💡 Make sure you have run pretrain.py first!")
        return
    
    # Check if query provided via command line
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        engine.query(query)
    else:
        # Interactive mode
        print("\n" + "=" * 60)
        print("Trained Model - Interactive Mode")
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
