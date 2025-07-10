#!/usr/bin/env python3
"""
Quick Setup Script for ArchBot Standalone

This script helps you set up the ArchBot chatbot quickly by:
1. Installing dependencies
2. Setting up environment
3. Creating directories
4. Providing next steps

Usage:
    python quick_setup.py
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header():
    """Print a nice header"""
    print("=" * 60)
    print("🤖 ArchBot Standalone - Quick Setup")
    print("=" * 60)
    print()

def print_step(step_num, title, description=""):
    """Print a setup step"""
    print(f"📋 Step {step_num}: {title}")
    if description:
        print(f"   {description}")
    print()

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher required")
        print(f"   Current version: {sys.version_info.major}.{sys.version_info.minor}")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    
    requirements_files = [
        "requirements_web_enhanced.txt",
        "requirements.txt"
    ]
    
    # Try enhanced requirements first
    for req_file in requirements_files:
        if os.path.exists(req_file):
            try:
                subprocess.check_call([
                    sys.executable, "-m", "pip", "install", "-r", req_file
                ])
                print(f"✅ Dependencies installed from {req_file}")
                return True
            except subprocess.CalledProcessError as e:
                print(f"⚠️  Failed to install from {req_file}: {e}")
                continue
    
    print("❌ Failed to install dependencies")
    return False

def setup_environment():
    """Set up environment file"""
    print("🔧 Setting up environment...")
    
    if os.path.exists(".env"):
        print("⚠️  .env file already exists")
        response = input("   Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("   Skipping environment setup")
            return True
    
    env_content = """# Google Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Vector Database Configuration
CHROMA_DB_PATH=./vectordb
REPOSITORY_PATH=./data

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
    
    try:
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ .env file created")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = ["data", "vectordb", "logs"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✅ {directory}/")
    
    return True

def check_files():
    """Check if all required files are present"""
    print("🔍 Checking required files...")
    
    required_files = [
        "archbotenhanced_web_simple.py",
        "archbotenhanced.py",
        "Create_VectorDB_Enhanced.py",
        "config/settings.py",
        "src/llm/gemini_client.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
        else:
            print(f"   ✅ {file_path}")
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    
    print("✅ All required files present")
    return True

def print_next_steps():
    """Print what the user needs to do next"""
    print()
    print("🎯 Next Steps:")
    print("=" * 40)
    print()
    print("1. 🔑 Add your API key:")
    print("   - Get key from: https://makersuite.google.com/app/apikey")
    print("   - Edit .env file and replace 'your_gemini_api_key_here'")
    print()
    print("2. 📄 Add your architecture data:")
    print("   - Copy .md and .adoc files to the data/ directory")
    print("   - These are the files the chatbot will search through")
    print()
    print("3. 🗄️  Create vector database:")
    print("   python Create_VectorDB_Enhanced.py --source ./data --output ./vectordb")
    print()
    print("4. 🚀 Start the chatbot:")
    print("   python archbotenhanced_web_simple.py")
    print()
    print("5. 🌐 Access your chatbot at:")
    print("   http://localhost:5000")
    print()
    print("=" * 40)
    print("💡 Need help? Check the README.md file!")
    print("=" * 40)

def main():
    """Main setup function"""
    print_header()
    
    # Check Python version
    print_step(1, "Checking Python Version")
    if not check_python_version():
        return
    print()
    
    # Check files
    print_step(2, "Checking Required Files")
    if not check_files():
        print("❌ Setup cannot continue - missing required files")
        return
    print()
    
    # Install dependencies
    print_step(3, "Installing Dependencies")
    if not install_dependencies():
        print("⚠️  You may need to install dependencies manually")
    print()
    
    # Setup environment
    print_step(4, "Setting Up Environment")
    if not setup_environment():
        print("⚠️  You may need to create .env file manually")
    print()
    
    # Create directories
    print_step(5, "Creating Directories")
    create_directories()
    print()
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main() 