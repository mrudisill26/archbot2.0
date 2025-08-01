# ArchBot Widget - AI Architecture Assistant

A floating widget chatbot interface that provides intelligent answers about Red Hat architecture patterns, demos, and best practices. The widget appears as a helper agent in the corner of your screen.

> **📁 Ready to Use**: This repository includes 74 Red Hat architecture documents. Just follow the setup steps below to get started!

## 🚀 Quick Setup (3 Steps)

### Step 1: Install Dependencies
```bash
# Install Python requirements
pip install -r requirements_web_enhanced.txt
```

### Step 2: Get Your Google Gemini API Key
1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a new API key (free tier available)
3. Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_api_key_here
```

### Step 3: Create the Knowledge Base
```bash
# Index the included architecture documents (one-time setup)
python Create_VectorDB_Enhanced.py --source ./data/raw --output ./vectordb
```

## 🎯 Run the Widget
```bash
python archbotenhanced_web_widget.py
```

Then open your browser to: **http://localhost:5000**

You'll see a floating chat widget in the bottom-right corner that you can interact with!

## 💬 What You Can Ask

### Demo Requests
- "I want a Kubernetes demo"
- "Show me an Ansible automation demo"  
- "Give me a microservices demonstration"

### How-To Questions
- "How do I implement CI/CD pipeline?"
- "What are container security best practices?"
- "How to set up monitoring with Prometheus?"

### Technology Comparisons
- "Compare Docker vs Podman"
- "What's the difference between Kubernetes and OpenShift?"
- "Compare AWS vs Azure for container hosting"

## 🔧 Configuration Options

### Run on Different Port
```bash
python archbotenhanced_web_widget.py --port 8080
```

### Run on All Network Interfaces
```bash
python archbotenhanced_web_widget.py --host 0.0.0.0
```

### Custom Database Location
```bash
python archbotenhanced_web_widget.py --database /path/to/your/vectordb
```

## 🐛 Troubleshooting

### "No vector databases found"
**Solution**: Run the knowledge base creation step:
```bash
python Create_VectorDB_Enhanced.py --source ./data/raw --output ./vectordb
```

### "GEMINI_API_KEY environment variable is required"  
**Solution**: Create a `.env` file with your API key:
```env
GEMINI_API_KEY=your_actual_api_key_here
```

### "ModuleNotFoundError" or Missing Dependencies
**Solution**: Install the requirements:
```bash
pip install -r requirements_web_enhanced.txt
```

## 📁 What's Included

This repository contains 74 pre-loaded Red Hat architecture documents covering:
- **Container Platforms**: Kubernetes, OpenShift, Docker
- **Automation**: Ansible, Terraform, CI/CD
- **Cloud Platforms**: AWS, Azure, multi-cloud
- **Integration**: API management, event streaming
- **Security**: Authentication, compliance, best practices
- **Demo Scenarios**: Real-world implementation examples

## 🎪 Widget Features

- **Floating Interface**: Unobtrusive corner widget
- **Smart Suggestions**: Learns from your questions
- **Conversation Memory**: Remembers context within each session
- **Technical Spell Check**: Corrects technical terms automatically
- **Document Summaries**: Aggregates information from multiple sources
- **Quick Actions**: Predefined buttons for common requests

---

**Get started in under 5 minutes!** 🚀

Just run: `python archbotenhanced_web_widget.py` and start chatting with your AI architecture assistant! 