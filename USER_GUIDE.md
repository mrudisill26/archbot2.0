# ArchBot User Guide

## Table of Contents
1. [What is ArchBot?](#what-is-archbot)
2. [How ArchBot Works](#how-archbot-works)
3. [Getting Started](#getting-started)
4. [How to Ask Effective Questions](#how-to-ask-effective-questions)
5. [Understanding AI Responses](#understanding-ai-responses)
6. [Question Types and Examples](#question-types-and-examples)
7. [Advanced Features](#advanced-features)
8. [Tips for Best Results](#tips-for-best-results)
9. [Limitations and Scope](#limitations-and-scope)
10. [Troubleshooting](#troubleshooting)
11. [Frequently Asked Questions](#frequently-asked-questions)

---

## What is ArchBot?

ArchBot is an AI-powered assistant designed to help you discover and navigate Red Hat architecture assets and technical documentation. Unlike traditional search engines that return keyword matches, ArchBot understands the intent behind your questions and provides personalized recommendations from Red Hat's comprehensive library of architecture patterns, demos, and implementation guides.

### Key Capabilities
- **Intelligent Query Understanding**: Analyzes your questions to understand what you're really looking for
- **Personalized Recommendations**: Provides 1-3 highly relevant Red Hat architecture assets tailored to your needs
- **Conversational Interface**: Maintains context across multiple questions in a conversation
- **Source Attribution**: Every recommendation includes verifiable source documents
- **Technical Spell Checking**: Automatically corrects technical terms and acronyms

---

## How ArchBot Works

### The AI Process Behind ArchBot

**1. Query Analysis**
When you ask a question, ArchBot's AI system:
- Classifies your question type (demo request, how-to guide, explanation, etc.)
- Extracts technical entities (technologies, platforms, concepts)
- Assesses your technical complexity level
- Identifies your target audience and business context

**2. Intelligent Document Retrieval**
ArchBot searches through 73 Red Hat architecture documents using:
- Semantic search technology that understands meaning, not just keywords
- Vector embeddings that capture the conceptual relationships between your query and documentation
- Advanced ranking algorithms that prioritize the most relevant and appropriate assets

**3. Response Generation**
The AI generates responses by:
- Selecting the most relevant documents based on your specific question type
- Creating personalized explanations tailored to your technical level
- Formatting responses with clear source attribution
- Maintaining conversation context for follow-up questions

**4. Continuous Learning**
Throughout your session, ArchBot:
- Builds a profile of your technical interests
- Adapts recommendations based on your conversation history
- Provides increasingly personalized suggestions

---

## Getting Started

### Accessing ArchBot

**Web Widget Interface**
- Open your web browser and navigate to the ArchBot URL
- Look for the floating chat widget in the bottom-right corner of the page
- Click the chat button to open the interface

**Full-Page Web Interface**
- Access the full chat interface for extended conversations
- Includes sidebar features showing your session statistics and interests

**Command Line Interface**
- For terminal-based interactions: `python archbotenhanced.py`
- Ideal for quick technical lookups during development work

### Your First Interaction

1. **Start Simple**: Begin with a clear, specific question
2. **Be Direct**: State what you're looking for (demo, guide, explanation)
3. **Include Context**: Mention relevant technologies or use cases
4. **Ask Follow-ups**: Build on previous responses for deeper insights

**Example First Questions:**
- "I want a demo for OpenShift virtualization"
- "What is event-driven automation?"
- "How do I implement container security best practices?"

---

## How to Ask Effective Questions

### Question Structure

**Best Practice Format:**
`[Action] + [Technology/Concept] + [Context/Use Case]`

**Examples:**
- **Good**: "Show me a demo for Kubernetes edge computing in healthcare"
- **Better**: "I want a demo for OpenShift virtualization"
- **Best**: "How do I implement microservices monitoring with Prometheus on OpenShift?"

### Specificity Levels

**Too Vague:**
- "Tell me about containers"
- "Show me Red Hat stuff"

**Just Right:**
- "What are container security best practices?"
- "I need a demo for SAP integration with OpenShift"

**Very Specific:**
- "How do I implement GitOps deployment pipelines for microservices on ROSA?"

### Context Matters

Include relevant context to get better recommendations:
- **Industry**: "for healthcare applications"
- **Platform**: "on AWS" or "on Azure"
- **Scale**: "for enterprise environments"
- **Use Case**: "for edge computing scenarios"

---

## Understanding AI Responses

### Response Format

Every ArchBot response follows a consistent structure:

**1. Contextual Explanation**
- Brief answer or explanation relevant to your question
- Tailored to your technical level and question type

**2. Recommended Resources**
```
Here are [X] resources you should check out!

1. **[Asset Title]** (asset type) - Explanation of relevance
   *File: filename.adoc*
2. **[Asset Title]** (asset type) - Explanation of relevance
   *File: filename.adoc*
```

**3. Source Attribution**
- Every recommendation includes the exact source document filename
- Asset types indicate the nature of the resource (demo, guide, reference)

### Asset Types Explained

- **demo**: Hands-on demonstrations and interactive examples
- **guide**: Step-by-step implementation instructions
- **reference**: Technical documentation and specifications
- **solution**: Complete architecture patterns and blueprints

### Response Tailoring

ArchBot adapts responses based on:
- **Question Type**: Demo requests get practical examples; explanations get conceptual guidance
- **Technical Level**: Responses adjust complexity based on your query sophistication
- **Conversation Context**: Follow-up questions reference previous discussion
- **User Profile**: Recommendations become more personalized over time

---

## Question Types and Examples

### 1. Demo Requests
**When to Use**: You want to see working examples or interactive demonstrations

**Example Questions:**
- "I want a demo for Ansible automation"
- "Show me a Kubernetes deployment demo"
- "Do you have demonstrations of edge computing solutions?"

**What You Get**: Hands-on demos with practical examples you can follow

### 2. Technical Explanations
**When to Use**: You need to understand concepts, technologies, or approaches

**Example Questions:**
- "What is hybrid cloud architecture?"
- "Explain event-driven automation"
- "What are microservices?"

**What You Get**: Clear, conversational explanations with supporting resources

### 3. How-To Guides
**When to Use**: You need step-by-step implementation guidance

**Example Questions:**
- "How do I implement CI/CD pipelines?"
- "How to deploy applications on OpenShift?"
- "How do I set up container monitoring?"

**What You Get**: Actionable implementation guides and best practices

### 4. Comparison Requests
**When to Use**: You need to understand differences between technologies or approaches

**Example Questions:**
- "Compare Docker vs Podman"
- "Microservices vs monolithic architecture"
- "OpenShift vs vanilla Kubernetes"

**What You Get**: Balanced analysis with trade-offs and decision criteria

### 5. Best Practices
**When to Use**: You want proven approaches and industry standards

**Example Questions:**
- "Container security best practices"
- "Best practices for cloud migration"
- "OpenShift deployment best practices"

**What You Get**: Proven patterns and recommended approaches

### 6. Technology Selection
**When to Use**: You need help choosing between options

**Example Questions:**
- "Which database technology for analytics workloads?"
- "Best container platform for edge computing?"
- "Recommended monitoring solution for microservices?"

**What You Get**: Decision criteria and technology recommendations

---

## Advanced Features

### Conversation Memory
ArchBot remembers your conversation history within a session:
- **Follow-up Questions**: "Tell me more about that" or "What about security?"
- **Context Building**: Each response builds on previous discussion
- **Reference Previous Topics**: "How does this compare to the OpenShift demo you mentioned?"

### User Profiling
As you interact with ArchBot, it learns your interests:
- **Technical Focus Areas**: Identifies your primary technology interests
- **Personalized Suggestions**: Provides recommendations based on your query patterns
- **Adaptive Responses**: Adjusts technical complexity to match your level

### Spell Checking
ArchBot automatically corrects technical terms:
- **Silent Correction**: Misspelled terms are corrected without notification
- **Technical Vocabulary**: Specialized correction for Red Hat technologies
- **Acronym Recognition**: Understands and expands common technical acronyms

### Multi-Interface Support
Choose the interface that works best for your workflow:
- **Floating Widget**: Non-intrusive chat while working on other tasks
- **Full-Page Chat**: Extended conversations with detailed sidebar information
- **Command Line**: Quick terminal-based interactions for developers

---

## Tips for Best Results

### Do's
- **Be Specific**: Include technology names, use cases, and context
- **Use Natural Language**: Ask questions as you would to a colleague
- **Ask Follow-ups**: Build on responses to get deeper insights
- **Mention Your Role**: "As a solution architect" or "for a customer demo"
- **Include Industry Context**: "for healthcare" or "in financial services"

### Don'ts
- **Avoid Single Keywords**: Instead of "Kubernetes," ask "How do I deploy applications on Kubernetes?"
- **Don't Skip Context**: Instead of "Show me demos," ask "Show me demos for container security"
- **Avoid Compound Questions**: Ask one thing at a time for clearer responses
- **Don't Expect Real-time Data**: ArchBot works with static documentation, not live system data

### Getting More Specific Results
- **Start Broad, Then Narrow**: Begin with general questions, then ask for specifics
- **Use Technology Names**: Mention specific Red Hat products or technologies
- **Specify Your Environment**: Include platform details (AWS, Azure, on-premises)
- **Indicate Complexity Level**: "Simple overview" vs "detailed implementation guide"

---

## Limitations and Scope

### What ArchBot Can Do
- Recommend Red Hat architecture assets and demos
- Explain Red Hat technologies and concepts
- Provide implementation guidance from official documentation
- Compare Red Hat solutions and approaches
- Suggest best practices for Red Hat technologies

### What ArchBot Cannot Do
- **Access Live Systems**: No real-time data or current system status
- **Custom Code Generation**: Cannot write specific code for your environment
- **Non-Red Hat Technologies**: Limited knowledge outside Red Hat ecosystem
- **Current Events**: No access to recent news or updates beyond the document corpus
- **Personal Data**: Cannot access or remember information between different sessions

### Knowledge Scope
- **Document Base**: 73 Red Hat architecture documents
- **Technology Coverage**: Red Hat OpenShift, Ansible, middleware, and partner integrations
- **Industry Focus**: Telecommunications, financial services, healthcare, retail, manufacturing
- **Content Types**: Demos, implementation guides, reference architectures, best practices

### Response Accuracy
- **Source Grounded**: All recommendations come from verified Red Hat documentation
- **Attribution Required**: Every response includes source file references
- **Hallucination Prevention**: RAG approach prevents AI from generating unsupported information
- **Verification Encouraged**: Users can access original source documents for validation

---

## Troubleshooting

### Common Issues and Solutions

**Problem**: ArchBot returns "No relevant documents found"
**Solution**: 
- Try broader terms or different question phrasing
- Check if your query relates to Red Hat technologies
- Use more general technology terms

**Problem**: Responses seem too basic or too advanced
**Solution**:
- Specify your technical level in the question
- Ask for "beginner overview" or "detailed implementation"
- Provide context about your role and experience

**Problem**: Getting irrelevant recommendations
**Solution**:
- Be more specific about your use case
- Include technology names and context
- Ask follow-up questions to clarify requirements

**Problem**: Chat interface not responding
**Solution**:
- Check internet connection (requires access to Google Gemini API)
- Refresh the web page
- Try the command-line interface as an alternative

**Problem**: Conversation context seems lost
**Solution**:
- Conversation memory is session-based only
- Start a new session if context becomes confused
- Be explicit in questions rather than relying on implied context

### When to Start a New Session
- Switching to completely different technology topics
- If conversation context becomes confused or irrelevant
- When responses seem inconsistent with your current needs
- After extended periods of inactivity

---

## Frequently Asked Questions

**Q: How is ArchBot different from regular search?**
A: ArchBot understands intent and context, not just keywords. It analyzes your question type, extracts technical entities, and provides personalized recommendations rather than generic search results.

**Q: Can ArchBot help with non-Red Hat technologies?**
A: ArchBot's knowledge is focused on Red Hat technologies and their ecosystem. While it may mention partner technologies in context, it's most effective for Red Hat-specific queries.

**Q: Are the recommendations always up to date?**
A: ArchBot works with a curated set of 73 Red Hat architecture documents. The information is current as of the document publication dates, but may not reflect the very latest product updates.

**Q: Can I save or export conversations?**
A: Currently, conversations are only maintained during active sessions. The system doesn't persist conversation history between sessions.

**Q: How does ArchBot protect my privacy?**
A: ArchBot only processes your technical queries and doesn't store personal information. Conversation data is temporary and cleared when sessions end. All processing occurs through Google's Gemini API.

**Q: What if I need information not covered in the documentation?**
A: ArchBot is limited to its document corpus. For information beyond these resources, consult official Red Hat documentation, support channels, or your Red Hat account team.

**Q: Can ArchBot generate custom code for my environment?**
A: No, ArchBot provides guidance and references to existing documentation rather than generating custom code. It points you to relevant examples and implementation guides.

**Q: How accurate are ArchBot's recommendations?**
A: ArchBot's recommendations are grounded in official Red Hat documentation and include source attribution for verification. However, always validate recommendations against your specific requirements and environment.

**Q: Can multiple people use ArchBot simultaneously?**
A: Yes, ArchBot supports multiple concurrent users with isolated sessions. Each user's conversation history and preferences are maintained separately.

**Q: What browsers and devices does ArchBot support?**
A: ArchBot works in any modern web browser with JavaScript enabled. The web interfaces are responsive and work on both desktop and mobile devices.

---

## Getting Help

### Additional Resources
- **README.md**: Technical setup and installation information
- **AI_ASSESSMENT_README.md**: Detailed technical documentation about the AI system
- **Source Documents**: Access original Red Hat architecture documents referenced in responses

### Contact Information
For technical issues or questions about ArchBot itself, contact your Red Hat technical team or system administrator.

For questions about specific Red Hat technologies mentioned in responses, consult official Red Hat documentation and support channels.

---

*Last Updated: [Current Date]*
*Version: 1.0* 