# Enhanced ArchBot Web Interface

A sophisticated web interface for the Enhanced ArchBotTwo system that provides an intelligent, conversational search experience for architecture assets and technical documentation.

> **📁 Data Files Included**: This repository comes with 74 architecture documents already uploaded in the `./data/raw` directory. No additional data setup is required!

## 🚀 Features

### Core Capabilities
- **Intelligent Query Analysis**: Advanced pattern recognition and question type detection
- **Personalized Recommendations**: User interest profiling and adaptive suggestions
- **Conversation Memory**: Context-aware responses with conversation history
- **Spell Checking**: Technical term correction and query enhancement
- **Multiple Interface Options**: Flask web app, Chainlit interface, or both
- **Session Management**: Multi-user support with isolated sessions
- **Real-time Chat**: Modern, responsive web interface

### Advanced Features
- **User Profiling**: Analyzes conversation history to understand technical interests
- **Smart Suggestions**: Contextual recommendations based on user behavior
- **Document Scoring**: Intelligent ranking based on user preferences
- **Technical Spell Check**: Specialized correction for technical terms
- **Follow-up Detection**: Understands conversation context and references
- **Demo Summarization**: Aggregates information from multiple related demos

## 📋 Prerequisites

### System Requirements
- Python 3.9 or higher
- 4GB+ RAM recommended
- Internet connection for Google Gemini API

### Required Services
- **Google Gemini API Key**: For AI-powered responses
- **Vector Database**: Pre-created using `Create_VectorDB_Enhanced.py`
- **Data Files**: Architecture documents are already included in the repository

## ⚡ Quick Start

Since the data files are already included in the repository, you can get started quickly:

1. **Set up your environment** → Get your Google Gemini API key
2. **Create the vector database** → Index the included 74 architecture documents  
3. **Run the web interface** → Start chatting with your architecture assets!

## 🛠️ Installation

### 1. Clone and Setup Environment

```bash
# Navigate to the project directory
cd /Users/mrudisil/Documents/Coding/CoderMolz/archbot2.0

# Activate your virtual environment
source ../venv_arch_bot/bin/activate

# Install enhanced web requirements
pip install -r requirements_web_enhanced.txt
```

### 2. Environment Configuration

Create or update your `.env` file:

```bash
# If not already created
python setup_env.py

# Edit the .env file
nano .env
```

Required environment variables:
```env
# Google Gemini API Configuration
GEMINI_API_KEY=your_actual_gemini_api_key_here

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
```

### 3. Create Vector Database (Required)

Before running the web interface, you need a vector database. The architecture documents are already included in the repository:

```bash
# Create vector database from the included architecture documents
python Create_VectorDB_Enhanced.py --source ./data/raw --output ./vectordb
```

This process will:
- Index all the included architecture documents (74 files already available)
- Extract metadata and titles from the existing documents
- Create embeddings using Google Gemini
- Store everything in ChromaDB

**Note**: The data files are already uploaded to the repository in the `./data/raw` directory, so no additional data setup is required.

## 🚀 Running the Application

### Basic Usage

```bash
# Run Flask web interface (recommended)
python archbotenhanced_web_simple.py

# Or specify interface type
python archbotenhanced_web_simple.py --interface flask

# Custom host and port
python archbotenhanced_web_simple.py --host 0.0.0.0 --port 8080
```

### Command Line Options

```bash
python archbotenhanced_web_simple.py [OPTIONS]

Options:
  --interface {flask,chainlit,both}  Web interface type (default: flask)
  --database PATH                    Path to vector database (default: ./vectordb)
  --port INTEGER                     Port for Flask server (default: 5000)
  --host TEXT                        Host for Flask server (default: localhost)
  --help                             Show this message and exit
```

### Interface Options

#### Flask Interface (Default)
```bash
python archbotenhanced_web_simple.py --interface flask
```
- **URL**: http://localhost:5000
- **Features**: Full web interface with personalized suggestions
- **Best for**: General use, production deployment

#### Chainlit Interface
```bash
python archbotenhanced_web_simple.py --interface chainlit
# Then run: chainlit run archbotenhanced_web_simple.py
```
- **Features**: Interactive chat interface with step-by-step processing
- **Best for**: Development, detailed interaction tracking

#### Both Interfaces
```bash
python archbotenhanced_web_simple.py --interface both
```
- **Features**: Flask web app + Chainlit available separately
- **Best for**: Development environments

## 💬 Usage Examples

### Demo Requests
```
"I want a kubernetes demo"
"Show me an ansible automation demo"
"Give me a microservices demonstration"
```

### Implementation Questions
```
"How do I implement CI/CD pipeline?"
"What are container security best practices?"
"How to set up monitoring with Prometheus?"
```

### Technology Comparisons
```
"Compare Docker vs Podman"
"What's the difference between Kubernetes and OpenShift?"
"Compare AWS vs Azure for container hosting"
```

### Architecture Patterns
```
"Show me event-driven architecture examples"
"What are microservices design patterns?"
"How to implement service mesh?"
```

## 🧠 Advanced Features

### User Profiling
The system learns from your queries to provide personalized suggestions:

```python
# Technical interest categories tracked:
- container_ecosystem (Kubernetes, Docker, OpenShift)
- development_tools (Ansible, Terraform, Jenkins)
- cloud_platforms (AWS, Azure, GCP)
- databases (PostgreSQL, MongoDB, Redis)
- monitoring (Prometheus, Grafana, Observability)
- security (Authentication, SSL, Authorization)
- networking (VPC, Load Balancers, Proxies)
- storage (Volumes, Backup, Persistence)
- microservices (Service Mesh, API Gateway)
- architecture (Design Patterns, Best Practices)
```

### Spell Checking
Automatic correction for technical terms:
```
"kuberentes" → "kubernetes"
"ansible" → "ansible"
"microservises" → "microservices"
```

### Session Management
Each user gets isolated conversation history:
```
GET /api/session/<session_id>        # Get session info
GET /api/interests/<session_id>      # Get user interests
GET /api/suggestions/<session_id>    # Get personalized suggestions
```

## 🔧 Configuration

### Web Interface Settings

Edit `archbotenhanced_web_simple.py` to customize:

```python
# Default suggestions
DEFAULT_SUGGESTIONS = [
    {"text": "I want a kubernetes demo", "icon": "🎯"},
    {"text": "Show me automation best practices", "icon": "🤖"},
    # Add your own suggestions
]

# User profiling thresholds
INTEREST_THRESHOLD = 0.2  # 20% of queries must mention topic
MAX_SUGGESTIONS = 5       # Maximum personalized suggestions
```

### Database Configuration

```python
# Vector database settings
CHUNK_SIZE = 1000         # Document chunk size
CHUNK_OVERLAP = 200       # Overlap between chunks
TOP_K_RETRIEVAL = 5       # Number of documents to retrieve
```

## 🌐 Production Deployment

### Using Gunicorn
```bash
# Install gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 archbotenhanced_web_simple:app
```

### Using Docker
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements_web_enhanced.txt .
RUN pip install -r requirements_web_enhanced.txt

COPY . .
EXPOSE 5000

CMD ["python", "archbotenhanced_web_simple.py", "--host", "0.0.0.0"]
```

### Environment Variables for Production
```env
# Production settings
FLASK_ENV=production
SECRET_KEY=your_secret_key_here
REDIS_URL=redis://localhost:6379/0  # For session storage
```

## 📊 API Endpoints

### Chat API
```bash
POST /api/chat
{
    "message": "I want a kubernetes demo",
    "session_id": "user123"
}
```

### Session Management
```bash
GET /api/session/<session_id>     # Get session info
GET /api/interests/<session_id>   # Get user interests
GET /api/suggestions/<session_id> # Get personalized suggestions
GET /api/health                   # Health check
```

## 🐛 Troubleshooting

### Common Issues

#### 1. "No vector databases found"
```bash
# Solution: Create vector database first (data files are already included)
python Create_VectorDB_Enhanced.py --source ./data/raw --output ./vectordb
```

#### 2. "GEMINI_API_KEY environment variable is required"
```bash
# Solution: Set up your API key
python setup_env.py
# Then edit .env file with your actual API key
```

#### 3. "Flask not installed"
```bash
# Solution: Install web requirements
pip install -r requirements_web_enhanced.txt
```

#### 4. "ModuleNotFoundError: No module named 'enhanced_file_loader'"
```bash
# Solution: This was fixed in the main installation
# Make sure you're in the correct directory and virtual environment
```

### Debug Mode
```bash
# Run in debug mode for detailed error messages
python archbotenhanced_web_simple.py --debug
```

### Logging
Check logs for detailed information:
```bash
# View application logs
tail -f logs/archbot.log

# Enable debug logging
export LOG_LEVEL=DEBUG
```

## 🔄 Updates and Maintenance

### Update Vector Database
```bash
# Rebuild with existing documents (or add new ones to ./data/raw)
python Create_VectorDB_Enhanced.py --source ./data/raw --output ./vectordb

# The web interface will automatically use the latest database
```

### Update Dependencies
```bash
# Update all packages
pip install -r requirements_web_enhanced.txt --upgrade

# Or update specific packages
pip install flask --upgrade
pip install langchain --upgrade
```

## 🎯 Performance Tips

### For Better Performance
1. **Use Redis for sessions** in production
2. **Enable caching** for frequently accessed data
3. **Use Gunicorn** with multiple workers
4. **Optimize chunk size** based on your document types
5. **Monitor memory usage** with large document sets

### Memory Management
```python
# Adjust these settings based on your system
CHUNK_SIZE = 800          # Smaller chunks for less memory
TOP_K_RETRIEVAL = 3       # Fewer documents for faster processing
```

## 📈 Monitoring

### Application Metrics
```bash
# Check application health
curl http://localhost:5000/api/health

# Monitor session activity
curl http://localhost:5000/api/session/stats
```

### Resource Usage
```bash
# Monitor memory usage
ps aux | grep archbotenhanced_web_simple

# Monitor disk usage (vector database)
du -sh ./vectordb/
```

## 🤝 Contributing

### Development Setup
```bash
# Install development dependencies
pip install -r requirements_web_enhanced.txt

# Run in development mode
export FLASK_ENV=development
python archbotenhanced_web_simple.py
```

### Code Structure
```
archbotenhanced_web_simple.py
├── UserProfiler        # User interest analysis
├── SpellChecker       # Technical term correction
├── ArchBotWeb         # Main chatbot class
├── Flask App          # Web interface
└── Chainlit Interface # Alternative interface
```

## 📄 License

This project is part of the Enhanced ArchBotTwo system. See the main project license for details.

## 🆘 Support

If you encounter issues:

1. **Check the troubleshooting section** above
2. **Verify your environment** setup (API key, vector database)
3. **Check the logs** for detailed error messages
4. **Ensure all dependencies** are installed correctly

For additional support, please check the main project documentation or create an issue in the project repository.

---

**Ready to explore your architecture assets with AI-powered intelligence!** 🚀

Start with: `python archbotenhanced_web_simple.py` and visit http://localhost:5000 