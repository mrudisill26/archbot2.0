#!/usr/bin/env python3
"""
Run ArchBot Chatbot - Simple Launcher

This script provides a simple way to start the ArchBot chatbot with
proper checks and error handling.

Usage:
    python run_chatbot.py
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header():
    """Print a nice header"""
    print("=" * 50)
    print("🤖 ArchBot Chatbot Launcher")
    print("=" * 50)
    print()

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    checks = []
    
    # Check for .env file
    if os.path.exists(".env"):
        print("   ✅ .env file found")
        checks.append(True)
    else:
        print("   ❌ .env file not found")
        print("   💡 Run: python quick_setup.py")
        checks.append(False)
    
    # Check for vector database
    if os.path.exists("vectordb") and os.listdir("vectordb"):
        print("   ✅ Vector database found")
        checks.append(True)
    else:
        print("   ❌ Vector database not found")
        print("   💡 Run: python Create_VectorDB_Enhanced.py --source ./data")
        checks.append(False)
    
    # Check for data directory
    if os.path.exists("data") and os.listdir("data"):
        print("   ✅ Data directory with files found")
        checks.append(True)
    else:
        print("   ❌ Data directory empty or missing")
        print("   💡 Add .md and .adoc files to data/ directory")
        checks.append(False)
    
    # Check for main script
    if os.path.exists("archbotenhanced_web_simple.py"):
        print("   ✅ Main chatbot script found")
        checks.append(True)
    else:
        print("   ❌ Main chatbot script not found")
        checks.append(False)
    
    print()
    return all(checks)

def check_api_key():
    """Check if API key is configured"""
    print("🔑 Checking API key...")
    
    if not os.path.exists(".env"):
        print("   ❌ .env file not found")
        return False
    
    with open(".env", "r") as f:
        content = f.read()
        if "your_gemini_api_key_here" in content:
            print("   ❌ API key not configured")
            print("   💡 Edit .env file and add your actual API key")
            return False
        elif "GEMINI_API_KEY=" in content:
            print("   ✅ API key configured")
            return True
        else:
            print("   ❌ API key not found in .env file")
            return False

def start_chatbot():
    """Start the chatbot"""
    print("🚀 Starting ArchBot chatbot...")
    print("   📍 URL: http://localhost:5000")
    print("   🔄 Press Ctrl+C to stop")
    print()
    print("=" * 50)
    
    try:
        # Run the chatbot
        subprocess.run([sys.executable, "archbotenhanced_web_simple.py"])
    except KeyboardInterrupt:
        print("\n👋 Chatbot stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting chatbot: {e}")

def print_setup_instructions():
    """Print setup instructions"""
    print("🛠️  Setup Required:")
    print("=" * 30)
    print()
    print("1. Run quick setup:")
    print("   python quick_setup.py")
    print()
    print("2. Add your API key:")
    print("   - Get key from: https://makersuite.google.com/app/apikey")
    print("   - Edit .env file")
    print()
    print("3. Add your data:")
    print("   - Copy .md and .adoc files to data/ directory")
    print()
    print("4. Create vector database:")
    print("   python Create_VectorDB_Enhanced.py --source ./data")
    print()
    print("5. Run this script again:")
    print("   python run_chatbot.py")
    print()

def main():
    """Main function"""
    print_header()
    
    # Check requirements
    if not check_requirements():
        print_setup_instructions()
        return
    
    # Check API key
    if not check_api_key():
        print_setup_instructions()
        return
    
    # All checks passed, start the chatbot
    start_chatbot()

if __name__ == "__main__":
    main() 