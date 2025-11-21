"""
Query Gemini File Search Model
==============================

Script để test query Gemini model sau khi setup.
"""

import sys
import os
import json
from pathlib import Path
from google import genai
from google.genai import types


class GeminiQueryEngine:
    """Query engine cho Gemini File Search"""
    
    def __init__(self, config_dir: str = "./config"):
        self.config_dir = Path(config_dir)
        
        # Load metadata
        with open(self.config_dir / "metadata.json", 'r') as f:
            self.metadata = json.load(f)
        
        # Load store name
        with open(self.config_dir / "store_name.txt", 'r') as f:
            self.store_name = f.read().strip()
        
        print(f"📦 Loading Gemini File Search...")
        print(f"   Store: {self.store_name}")
        print(f"   Model: {self.metadata['model']}")
        print(f"   Files: {self.metadata['num_files']}")
        
        # Setup client
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("❌ GOOGLE_API_KEY not found!")
        
        os.environ["GOOGLE_API_KEY"] = api_key
        self.client = genai.Client()
        
        print(f"✅ Model loaded successfully!")
    
    def query(self, query: str):
        """Query Gemini với file search"""
        print(f"\n🔍 Query: '{query}'")
        print("-" * 60)
        
        try:
            response = self.client.models.generate_content(
                model=self.metadata['model'],
                contents=query,
                config=types.GenerateContentConfig(
                    tools=[{"file_search": {"file_search_store_names": [self.store_name]}}]
                )
            )
            
            print(f"\n💬 Response:\n{response.text}")
            return response.text
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return None


def main():
    """Main function"""
    # Initialize query engine
    try:
        engine = GeminiQueryEngine()
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return
    
    # Check if query provided via command line
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        engine.query(query)
    else:
        # Interactive mode
        print("\n" + "=" * 60)
        print("Gemini File Search - Interactive Mode")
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
