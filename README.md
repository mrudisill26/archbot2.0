# 🤖 ArchBot Standalone - Enhanced Web Chatbot

This is a standalone version of the Enhanced ArchBotTwo web chatbot with all required dependencies included.

## 📁 What's Included

This folder contains all the necessary files to run the chatbot:

```
archbot_standalone/
├── archbotenhanced_web_simple.py  # Main web interface script
├── archbotenhanced.py             # Core chatbot logic
├── Create_VectorDB_Enhanced.py    # Vector database creation
├── config/                        # Configuration files
├── src/                          # Core processing modules
├── requirements*.txt             # Python dependencies
├── setup_env.py                  # Environment setup helper
└── README.md                     # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install required Python packages
pip install -r requirements_web_enhanced.txt

# Or install basic requirements first
pip install -r requirements.txt
```

### 2. Set Up Environment

```bash
# Run the setup script to create .env file
python setup_env.py

# Then edit .env file and add your Google Gemini API key
# Get your API key from: https://makersuite.google.com/app/apikey
```

### 3. Create Vector Database

**You need to add your architecture data first!**

```bash
# Create a 'data' directory and add your architecture files (.md, .adoc)
mkdir data
# Copy your architecture files to the data directory

# Then create the vector database
python Create_VectorDB_Enhanced.py --source ./data --output ./vectordb
```

### 4. Run the Chatbot

```bash
# Start the web interface
python archbotenhanced_web_simple.py

# The chatbot will be available at: http://localhost:5000
```

## 📊 Features

- **🌐 Web Interface**: Beautiful Flask-based web UI
- **🧠 Advanced AI**: Intelligent question type detection
- **💬 Conversation Memory**: Remembers conversation context
- **🎯 Personalization**: Learns your preferences over time
- **🔍 Smart Search**: Semantic search through your architecture assets
- **📱 Responsive Design**: Works on desktop and mobile

## 🛠️ Data Requirements

The chatbot needs architecture documentation to search through:

1. **Create a data directory**: `mkdir data`
2. **Add your files**: Copy `.md` and `.adoc` files to the data directory
3. **Create vector database**: Run `python Create_VectorDB_Enhanced.py`

### Supported File Types
- Markdown files (`.md`)
- AsciiDoc files (`.adoc`)

## 🔧 Configuration

### Environment Variables
Create a `.env` file with:
```
GEMINI_API_KEY=your_api_key_here
CHROMA_DB_PATH=./vectordb
REPOSITORY_PATH=./data
```

### Command Line Options
```bash
# Different interface types
python archbotenhanced_web_simple.py --interface flask     # Flask only
python archbotenhanced_web_simple.py --interface chainlit  # Chainlit only
python archbotenhanced_web_simple.py --interface both      # Both interfaces

# Custom database path
python archbotenhanced_web_simple.py --database ./my_vectordb

# Custom port
python archbotenhanced_web_simple.py --port 8080
```

## 📖 Usage Examples

### Demo Requests
- "I want a demo for kubernetes deployment"
- "Show me a cloud migration demo"

### How-to Guides
- "How do I implement microservices monitoring?"
- "How to set up CI/CD pipeline?"

### Best Practices
- "What are container security best practices?"
- "Show me architecture patterns for scalability"

### Comparisons
- "Compare Docker vs Podman"
- "Kubernetes vs OpenShift differences"

## 🔍 Troubleshooting

### Common Issues

**1. No vector database found**
```bash
# Create one first
python Create_VectorDB_Enhanced.py --source ./data
```

**2. API key not configured**
```bash
# Run setup and add your key
python setup_env.py
# Edit .env file with your actual API key
```

**3. Missing dependencies**
```bash
# Install all requirements
pip install -r requirements_web_enhanced.txt
```

**4. Port already in use**
```bash
# Use a different port
python archbotenhanced_web_simple.py --port 8080
```

## 🎯 Tips for Best Results

1. **Add Quality Data**: Include well-structured architecture documentation
2. **Use Clear Queries**: Be specific about what you're looking for
3. **Try Different Question Types**: The AI adapts to different question styles
4. **Provide Feedback**: The system learns from usage patterns

## 📁 Directory Structure After Setup

```
archbot_standalone/
├── archbotenhanced_web_simple.py
├── archbotenhanced.py
├── config/
├── src/
├── data/                    # Your architecture files (you add these)
├── vectordb/               # Generated vector database
├── logs/                   # Application logs
├── .env                    # Your API configuration
└── requirements*.txt
```

## 🚀 Ready to Use!

Once you've followed the setup steps, your chatbot will be ready to help you explore your architecture assets intelligently!

Access your chatbot at: **http://localhost:5000** 