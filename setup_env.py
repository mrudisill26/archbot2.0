"""
Setup script to create .env file with proper configuration.
Run this script to set up your environment configuration.
"""

import os
from pathlib import Path

def create_env_file():
    """Create .env file with default configuration."""
    
    env_content = """# Google Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Vector Database Configuration
CHROMA_DB_PATH=./vectordb
REPOSITORY_PATH=./data/raw

# Text Processing Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Retrieval Configuration
TOP_K_RETRIEVAL=5

# LLM Configuration
TEMPERATURE=0.1
MAX_TOKENS=2048

# Logging Configuration
LOG_LEVEL=INFO
"""
    
    env_file = Path(".env")
    
    if env_file.exists():
        response = input(".env file already exists. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Setup cancelled.")
            return False
    
    try:
        with open(env_file, 'w') as f:
            f.write(env_content)
        
        print("✅ .env file created successfully!")
        print("\n🔑 Next steps:")
        print("1. Get your Gemini API key from: https://makersuite.google.com/app/apikey")
        print("2. Edit .env file and replace 'your_gemini_api_key_here' with your actual API key")
        print("3. Run: python examples/simple_rag_example.py")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

def check_api_key():
    """Check if Gemini API key is configured."""
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key or api_key == "your_gemini_api_key_here":
        print("⚠️  Gemini API key not configured!")
        print("\n🔑 To get your API key:")
        print("1. Go to https://makersuite.google.com/app/apikey")
        print("2. Create a new API key")
        print("3. Edit .env file and replace 'your_gemini_api_key_here' with your key")
        return False
    else:
        print("✅ Gemini API key is configured!")
        return True

def main():
    """Main setup function."""
    print("🚀 LangGraph RAG Project Setup")
    print("=" * 40)
    
    # Create .env file
    if create_env_file():
        print("\n" + "=" * 40)
        
        # Check if API key is configured
        check_api_key()
        
        print("\n📁 Project structure will be created automatically when you run the example.")
        print("\n🧪 Ready to test! Run:")
        print("   python examples/simple_rag_example.py")

if __name__ == "__main__":
    main() 