"""
Pretrain Gemini File Search Model
=================================

Script này sẽ:
1. Upload tất cả markdown files lên Google File Search Store
2. Tạo File Search Store với files đã upload
3. Lưu store name để backend sử dụng

Output:
- config/store_name.txt (file search store name)
- config/metadata.json
"""

import os
import time
import json
from pathlib import Path
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv


class GeminiFileSearchPretrainer:
    """Setup Gemini File Search với React documentation"""
    
    def __init__(self, content_dir: str = "../../content"):
        self.content_dir = Path(content_dir)
        self.config_dir = Path("./config")
        self.config_dir.mkdir(exist_ok=True)
        
        # Load .env từ root directory
        env_path = Path(__file__).parent.parent.parent / ".env"
        load_dotenv(env_path)
        
        # Setup Google API
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("❌ GOOGLE_API_KEY not found in environment variables!\n" +
                           "   Make sure .env file exists in root directory with GOOGLE_API_KEY")
        
        self.client = genai.Client(api_key=api_key)
    
    def create_file_search_store(self) -> str:
        """Tạo File Search Store"""
        print("🔨 Creating File Search Store...")
        
        store = self.client.file_search_stores.create(
            config={'display_name': 'React Documentation Store'}
        )
        
        print(f"✅ Store created: {store.name}")
        return store.name
    
    def upload_and_import_files(self, store_name: str):
        """Upload và import tất cả markdown files vào store"""
        print("📤 Uploading and importing markdown files...")
        
        md_files = list(self.content_dir.glob("*.md"))
        total_files = len(md_files)
        
        print(f"   Found {total_files} files to upload")
        
        uploaded_count = 0
        for i, md_file in enumerate(md_files, 1):
            try:
                # Step 1: Upload file first
                uploaded_file = self.client.files.upload(
                    file=str(md_file),
                    config={'display_name': md_file.name}
                )
                
                # Step 2: Import file into store
                operation = self.client.file_search_stores.import_file(
                    file_search_store_name=store_name,
                    file_name=uploaded_file.name
                )
                
                # Wait for operation to complete
                while not operation.done:
                    time.sleep(2)
                    operation = self.client.operations.get(operation)
                
                uploaded_count += 1
                print(f"   ✅ [{i}/{total_files}] {md_file.name}")
                
            except Exception as e:
                print(f"   ❌ [{i}/{total_files}] {md_file.name}: {e}")
        
        print(f"\n✅ Uploaded {uploaded_count}/{total_files} files successfully")
    
    def save_config(self, store_name: str):
        """Lưu configuration"""
        print("💾 Saving configuration...")
        
        # Save store name
        with open(self.config_dir / "store_name.txt", 'w') as f:
            f.write(store_name)
        print(f"  ✅ Saved store_name.txt")
        
        # Save metadata
        metadata = {
            'created_at': datetime.now().isoformat(),
            'store_name': store_name,
            'model': 'gemini-1.5-flash',
            'num_files': len(list(self.content_dir.glob("*.md"))),
            'version': '1.0'
        }
        
        with open(self.config_dir / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"  ✅ Saved metadata.json")
        
        print(f"\n🎉 Configuration saved to: {self.config_dir}")
    
    def run(self):
        """Chạy toàn bộ setup pipeline"""
        print("=" * 60)
        print("🚀 Gemini File Search Setup - React Documentation")
        print("=" * 60)
        
        # Step 1: Create store
        store_name = self.create_file_search_store()
        
        # Step 2: Upload and import files
        self.upload_and_import_files(store_name)
        
        # Step 3: Save config
        self.save_config(store_name)
        
        print("\n✅ Setup completed successfully!")
        print("\n📝 Next steps:")
        print("  1. Test with: python query.py")
        print("  2. Backend will auto-load store from config/")


if __name__ == "__main__":
    try:
        pretrainer = GeminiFileSearchPretrainer()
        pretrainer.run()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Make sure:")
        print("   1. GOOGLE_API_KEY is set in environment")
        print("   2. You have internet connection")
        print("   3. Content directory exists")
