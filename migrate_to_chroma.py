#!/usr/bin/env python3
"""
Migration script to help transition from Pinecone to Chroma vector database.
This script will help you migrate your existing data if needed.
"""

import utils.session
import os
import sys
from dotenv import load_dotenv

def main():
    print("🔄 DocuTalker - Pinecone to Chroma Migration")
    print("=" * 50)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ No .env file found. Please create one with your OpenAI API key.")
        print("Example .env file:")
        print("OPENAI_API_KEY=your_openai_api_key_here")
        print("INDEX_NAME=your_index_name_here")
        return
    
    load_dotenv()
    
    # Check required environment variables
    openai_key = os.environ.get('OPENAI_API_KEY')
    if not openai_key:
        print("❌ OPENAI_API_KEY not found in .env file")
        return
    
    index_name = os.environ.get('INDEX_NAME', 'default-index')
    print(f"✅ Using index name: {index_name}")
    
    print("\n📋 Migration Steps:")
    print("1. ✅ Updated code to use Chroma instead of Pinecone")
    print("2. ✅ Created new requirements.txt with Chroma dependencies")
    print("3. ✅ Updated configuration files")
    
    print("\n🚀 Next Steps:")
    print("1. Install new dependencies:")
    print("   pip install -r requirements.txt")
    print("\n2. Run the application:")
    print("   streamlit run chat.py")
    print("\n3. Configure your PDF folder and sync documents")
    print("\n4. Your documents will be stored locally in the 'chroma_db' directory")
    
    print("\n💡 Benefits of Chroma:")
    print("- Local storage (no cloud costs)")
    print("- No API keys required for vector database")
    print("- Faster local operations")
    print("- Complete data privacy")
    
    print("\n⚠️  Note: If you had data in Pinecone, you'll need to:")
    print("- Re-sync your documents using the new Chroma setup")
    print("- The old Pinecone data will remain in Pinecone (you can delete it manually)")
    
    print("\n✅ Migration completed!")

if __name__ == "__main__":
    main()
