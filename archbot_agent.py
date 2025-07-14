"""
ArchBot Agent - Compact Side-Screen Assistant

A condensed version of the Enhanced ArchBotTwo system designed for side-screen usage.
Preserves all core functionality while providing a minimal, focused chat interface.
"""

import os
import sys
import json
import time
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple
import difflib
from difflib import SequenceMatcher

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import Settings
from src.processing.embedder import Embedder
from src.vectorstore.chroma_store import ChromaStore
from src.vectorstore.retriever import Retriever
from src.llm.gemini_client import GeminiClient
from langchain_core.documents import Document

# Import the enhanced system
from archbotenhanced import (
    ArchBotTwoEnhanced, EnhancedQueryAnalysis, QuestionType, 
    DocumentProfile, RESPONSE_TEMPLATES
)

# Web framework imports
try:
    from flask import Flask, request, jsonify, render_template_string
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    print("⚠️  Flask not installed. Installing now...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "flask-cors"])
    from flask import Flask, request, jsonify, render_template_string
    from flask_cors import CORS
    FLASK_AVAILABLE = True

# ============================================================================
# SPELL CHECKER FOR TECHNICAL TERMS
# ============================================================================

class SpellChecker:
    """Technical term spell checker for architecture queries"""
    
    def __init__(self):
        # Common technical terms and their correct spellings
        self.technical_terms = {
            'kuberentes': 'kubernetes',
            'kubernets': 'kubernetes',
            'kubernettes': 'kubernetes',
            'kubernetes': 'kubernetes',
            'openshift': 'openshift',
            'ansible': 'ansible',
            'ansibel': 'ansible',
            'ansibile': 'ansible',
            'terraform': 'terraform',
            'terragrunt': 'terragrunt',
            'docker': 'docker',
            'doker': 'docker',
            'podman': 'podman',
            'containerd': 'containerd',
            'microservices': 'microservices',
            'microservice': 'microservices',
            'microservises': 'microservices',
            'micro-services': 'microservices',
            'devops': 'devops',
            'dev-ops': 'devops',
            'cicd': 'ci/cd',
            'ci/cd': 'ci/cd',
            'jenkins': 'jenkins',
            'jenkin': 'jenkins',
            'gitlab': 'gitlab',
            'git-lab': 'gitlab',
            'github': 'github',
            'git-hub': 'github',
            'prometheus': 'prometheus',
            'prometeus': 'prometheus',
            'grafana': 'grafana',
            'grafanna': 'grafana',
            'elasticsearch': 'elasticsearch',
            'elastic-search': 'elasticsearch',
            'kibana': 'kibana',
            'mongodb': 'mongodb',
            'mongo-db': 'mongodb',
            'postgresql': 'postgresql',
            'postgres': 'postgresql',
            'mysql': 'mysql',
            'redis': 'redis',
            'apache': 'apache',
            'nginx': 'nginx',
            'ingress': 'ingress',
            'egress': 'egress',
            'istio': 'istio',
            'linkerd': 'linkerd',
            'helm': 'helm',
            'operator': 'operator',
            'operators': 'operators',
            'crd': 'crd',
            'crds': 'crds',
            'rbac': 'rbac',
            'oauth': 'oauth',
            'saml': 'saml',
            'ldap': 'ldap',
            'ssl': 'ssl',
            'tls': 'tls',
            'certificate': 'certificate',
            'certificates': 'certificates',
            'networking': 'networking',
            'network': 'network',
            'vpc': 'vpc',
            'subnet': 'subnet',
            'subnets': 'subnets',
            'firewall': 'firewall',
            'security': 'security',
            'authentication': 'authentication',
            'authorization': 'authorization',
            'monitoring': 'monitoring',
            'observability': 'observability',
            'logging': 'logging',
            'metrics': 'metrics',
            'alerting': 'alerting',
            'alerts': 'alerts',
            'dashboard': 'dashboard',
            'dashboards': 'dashboards',
            'api': 'api',
            'apis': 'apis',
            'rest': 'rest',
            'restful': 'restful',
            'graphql': 'graphql',
            'grpc': 'grpc',
            'websocket': 'websocket',
            'websockets': 'websockets',
            'kafka': 'kafka',
            'rabbitmq': 'rabbitmq',
            'activemq': 'activemq',
            'message': 'message',
            'messaging': 'messaging',
            'queue': 'queue',
            'queues': 'queues',
            'event': 'event',
            'events': 'events',
            'streaming': 'streaming',
            'stream': 'stream',
            'streams': 'streams',
            'pipeline': 'pipeline',
            'pipelines': 'pipelines',
            'deployment': 'deployment',
            'deployments': 'deployments',
            'service': 'service',
            'services': 'services',
            'pod': 'pod',
            'pods': 'pods',
            'container': 'container',
            'containers': 'containers',
            'volume': 'volume',
            'volumes': 'volumes',
            'configmap': 'configmap',
            'configmaps': 'configmaps',
            'secret': 'secret',
            'secrets': 'secrets',
            'namespace': 'namespace',
            'namespaces': 'namespaces',
            'cluster': 'cluster',
            'clusters': 'clusters',
            'node': 'node',
            'nodes': 'nodes',
            'master': 'master',
            'worker': 'worker',
            'workers': 'workers',
            'load': 'load',
            'loadbalancer': 'load balancer',
            'load-balancer': 'load balancer',
            'balancer': 'balancer',
            'proxy': 'proxy',
            'reverse-proxy': 'reverse proxy',
            'gateway': 'gateway',
            'gateways': 'gateways',
            'ingress-controller': 'ingress controller',
            'storage': 'storage',
            'persistent': 'persistent',
            'pv': 'pv',
            'pvc': 'pvc',
            'stateful': 'stateful',
            'stateless': 'stateless',
            'backup': 'backup',
            'backups': 'backups',
            'restore': 'restore',
            'disaster': 'disaster',
            'recovery': 'recovery',
            'high-availability': 'high availability',
            'ha': 'high availability',
            'scaling': 'scaling',
            'autoscaling': 'autoscaling',
            'auto-scaling': 'autoscaling',
            'horizontal': 'horizontal',
            'vertical': 'vertical',
            'hpa': 'hpa',
            'vpa': 'vpa',
            'architecture': 'architecture',
            'architectures': 'architectures',
            'pattern': 'pattern',
            'patterns': 'patterns',
            'design': 'design',
            'best-practices': 'best practices',
            'bestpractices': 'best practices',
            'governance': 'governance',
            'compliance': 'compliance',
            'audit': 'audit',
            'auditing': 'auditing',
        }
        
        # Sort by length (longest first) to catch longer terms first
        self.sorted_terms = sorted(self.technical_terms.keys(), key=len, reverse=True)
    
    def check_word(self, word: str) -> Optional[str]:
        """Check if a word needs correction"""
        word_lower = word.lower()
        
        # Exact match
        if word_lower in self.technical_terms:
            return self.technical_terms[word_lower]
        
        # Fuzzy match for close misspellings
        return self._fuzzy_match(word_lower)
    
    def _fuzzy_match(self, word: str) -> Optional[str]:
        """Find closest matching technical term"""
        best_match = None
        best_ratio = 0.0
        
        for term, correct in self.technical_terms.items():
            ratio = SequenceMatcher(None, word, term).ratio()
            if ratio > best_ratio and ratio > 0.8:  # 80% similarity threshold
                best_match = correct
                best_ratio = ratio
        
        return best_match
    
    def check_and_correct_query(self, query: str) -> Dict[str, Any]:
        """Check and correct technical terms in a query"""
        words = query.split()
        corrected_words = []
        corrections = []
        
        for word in words:
            # Clean punctuation for checking
            clean_word = word.strip('.,!?;:()[]{}"\'-')
            correction = self.check_word(clean_word)
            
            if correction and correction != clean_word.lower():
                # Preserve original punctuation
                corrected_word = word.replace(clean_word, correction)
                corrected_words.append(corrected_word)
                corrections.append({
                    'original': clean_word,
                    'corrected': correction,
                    'position': len(corrected_words) - 1
                })
            else:
                corrected_words.append(word)
        
        corrected_query = ' '.join(corrected_words)
        
        return {
            'original_query': query,
            'corrected_query': corrected_query,
            'corrections': corrections,
            'has_corrections': len(corrections) > 0
        }

# ============================================================================
# ARCHBOT AGENT - SIMPLIFIED VERSION
# ============================================================================

class ArchBotAgent(ArchBotTwoEnhanced):
    """Corner ArchBot agent with same logic as ArchBotWeb but simplified UI"""
    
    def __init__(self, db_path: str, collection_name: str, api_key: str):
        super().__init__(db_path, collection_name, api_key)
        self.spell_checker = SpellChecker()
        self.sessions = {}  # Simple session storage
        self.max_conversation_history = 10  # Keep last 10 exchanges
        print(f"🌐 Corner ArchBot Agent Ready with Same Enhanced Logic!")
        
    def agent_search_and_respond(self, query: str, session_id: str = "default") -> Dict[str, Any]:
        """Main method for agent chat functionality"""
        try:
            # Get or create session
            if session_id not in self.sessions:
                self.sessions[session_id] = {
                    'history': [],
                    'query_count': 0,
                    'created_at': time.time()
                }
            
            session = self.sessions[session_id]
            
            # Check and correct spelling
            spell_result = self.spell_checker.check_and_correct_query(query)
            corrected_query = spell_result['corrected_query']
            
            # Debug logging
            print(f"🔍 [DEBUG] Original query: {query}")
            print(f"🔍 [DEBUG] Corrected query: {corrected_query}")
            print(f"🔍 [DEBUG] Database path: {self.db_path}")
            print(f"🔍 [DEBUG] Collection name: {self.collection_name}")
            
            # Generate response with conversation memory
            response = self.search_and_respond_with_memory(corrected_query, session)
            
            # Update session
            session['history'].append({
                'query': query,
                'corrected_query': corrected_query,
                'response': response,
                'timestamp': time.time()
            })
            session['query_count'] += 1
            
            return {
                'success': True,
                'response': response,
                'query_count': session['query_count'],
                'spelling_corrected': spell_result['has_corrections'],
                'corrections': spell_result['corrections'] if spell_result['has_corrections'] else []
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'response': f"I encountered an error: {str(e)}"
            }
    
    def search_and_respond_with_memory(self, query: str, session: Dict[str, Any]) -> str:
        """Enhanced search with conversation memory - EXACT SAME LOGIC as ArchBotWeb"""
        try:
            # Check for spelling errors and corrections
            spell_result = self.spell_checker.check_and_correct_query(query)
            
            # Use corrected query for search if corrections were found
            search_query = spell_result['corrected_query'] if spell_result['has_corrections'] else query
            
            # Build conversation context
            conversation_context = self._build_conversation_context(session.get('history', []))
            
            # Check if this is a follow-up question
            is_followup = self._is_followup_question(query, session.get('history', []))
            
            # Check if this is a demo summary request
            is_demo_summary = self._is_demo_summary_request(query, session.get('history', []))
            
            # Handle demo summary requests specially
            if is_demo_summary:
                return self._handle_demo_summary_request(query, session.get('history', []))
            
            # Enhanced query analysis with conversation context
            analysis = self.query_analyzer.analyze_query(search_query)
            
            print(f"🔍 Detected: {analysis.question_type.value} (confidence: {analysis.confidence_score:.2f})")
            if analysis.technical_entities:
                print(f"🔧 Technical focus: {list(analysis.technical_entities.keys())}")
            if is_followup:
                print(f"💬 Follow-up question detected")
            if spell_result['has_corrections']:
                # Silent spelling correction - no notification to user
                pass
            
            # Retrieve documents using corrected query (limit to 5 for initial filtering, then cap at 3)
            retrieved_docs = self.retriever.retrieve(search_query, top_k=5)
            
            # If no results with corrected query and we made corrections, try original query
            if not retrieved_docs and spell_result['has_corrections']:
                print(f"📝 No results with corrected query, trying original query...")
                retrieved_docs = self.retriever.retrieve(query, top_k=5)
                if retrieved_docs:
                    # Reset spell correction flag since we're using original query
                    spell_result['has_corrections'] = False
                    search_query = query
                    analysis = self.query_analyzer.analyze_query(query)
            
            if not retrieved_docs:
                return self._generate_no_results_response_with_memory(analysis, conversation_context)
            
            # Process documents
            unique_docs = self._deduplicate_documents(retrieved_docs)
            sourceable_docs = []
            reference_only_docs = []
            
            for doc in unique_docs:
                if doc.metadata.get('reference_only', False):
                    reference_only_docs.append(doc)
                else:
                    sourceable_docs.append(doc)
            
            print(f"📚 Found {len(sourceable_docs)} sourceable documents, {len(reference_only_docs)} reference-only documents")
            
            # Generate document profiles for response generation
            sourceable_profiles = [self.query_analyzer.doc_analyzer.analyze_document(doc) for doc in sourceable_docs]
            reference_profiles = [self.query_analyzer.doc_analyzer.analyze_document(doc) for doc in reference_only_docs]
            
            # Generate response using parent class method
            response = self._generate_tailored_response(
                search_query, analysis, sourceable_docs, sourceable_profiles, reference_only_docs, reference_profiles
            )
            
            # Silent spelling correction - no notification to user
            if spell_result['has_corrections']:
                # Corrections were made silently, no notification needed
                pass
            
            return response
            
        except Exception as e:
            return f"❌ Error processing query: {str(e)}"
    
    def _rank_by_question_type(self, docs: List[Document], profiles: List[DocumentProfile], 
                              analysis, template: Dict) -> List[tuple[Document, DocumentProfile]]:
        """Rank documents by relevance (simplified version)"""
        scored_docs = []
        
        for doc, profile in zip(docs, profiles):
            try:
                base_score = self._calculate_base_score(doc, profile, analysis, template)
                scored_docs.append((doc, profile, base_score))
            except Exception as e:
                print(f"Error scoring document: {e}")
                scored_docs.append((doc, profile, 0.0))
        
        # Sort by score (highest first)
        scored_docs.sort(key=lambda x: x[2], reverse=True)
        
        return [(doc, profile) for doc, profile, _ in scored_docs]
    
    def _build_conversation_context(self, history: List[Dict[str, Any]]) -> str:
        """Build conversation context from history - SAME as ArchBotWeb"""
        if not history:
            return ""
        
        context_parts = []
        recent_history = history[-3:]  # Last 3 exchanges
        
        for i, exchange in enumerate(recent_history):
            context_parts.append(f"Previous Query {i+1}: {exchange['query']}")
            context_parts.append(f"Previous Response {i+1}: {exchange['response'][:200]}...")
        
        return "\n".join(context_parts)
    
    def _is_followup_question(self, query: str, history: List[Dict[str, Any]]) -> bool:
        """Check if current query is a follow-up to previous conversation"""
        if not history:
            return False
        
        followup_indicators = [
            'more about', 'tell me more', 'what else', 'other', 'additional',
            'also', 'besides', 'furthermore', 'what about', 'how about',
            'can you also', 'another', 'different', 'alternative'
        ]
        
        query_lower = query.lower()
        return any(indicator in query_lower for indicator in followup_indicators)
    
    def _is_demo_summary_request(self, query: str, history: List[Dict[str, Any]]) -> bool:
        """Check if user is asking for a summary of demos discussed"""
        if not history:
            return False
        
        summary_indicators = [
            'summarize', 'summary', 'recap', 'overview', 'list all',
            'what demos', 'which demos', 'show me all', 'give me a list'
        ]
        
        query_lower = query.lower()
        return any(indicator in query_lower for indicator in summary_indicators)
    
    def _handle_demo_summary_request(self, query: str, history: List[Dict[str, Any]]) -> str:
        """Handle requests for demo summaries"""
        if not history:
            return "I don't have any previous conversation to summarize."
        
        demo_mentions = []
        for exchange in history:
            response = exchange.get('response', '')
            if 'demo' in response.lower():
                # Extract demo-related content
                lines = response.split('\n')
                for line in lines:
                    if 'demo' in line.lower() and len(line.strip()) > 0:
                        demo_mentions.append(line.strip())
        
        if not demo_mentions:
            return "I haven't mentioned any specific demos in our conversation yet."
        
        # Create summary
        summary = "Here's a summary of the demos we've discussed:\n\n"
        for i, demo in enumerate(demo_mentions[:5], 1):  # Limit to 5 items
            summary += f"{i}. {demo}\n"
        
        return summary
    
    def _generate_no_results_response_with_memory(self, analysis, conversation_context: str) -> str:
        """Generate response when no results found, with conversation memory"""
        base_response = f"I couldn't find specific information about '{analysis.original_query}' in our architecture asset repository."
        
        if conversation_context:
            base_response += f"\n\nBased on our conversation, you might want to try asking about related topics or being more specific with your query."
        
        return base_response + "\n\nTry asking about:\n• Specific technologies or platforms\n• Implementation guides\n• Best practices\n• Architecture patterns"
    
    def _deduplicate_documents(self, documents: List[Document]) -> List[Document]:
        """Remove duplicate documents by filename"""
        unique_docs = []
        seen_filenames = set()
        
        for doc in documents:
            filename = doc.metadata.get('filename', '')
            if filename not in seen_filenames:
                unique_docs.append(doc)
                seen_filenames.add(filename)
        
        return unique_docs
    
    def _calculate_base_score(self, doc: Document, profile: DocumentProfile, analysis, template: Dict) -> float:
        """Calculate base relevance score for a document"""
        score = 0.0
        
        # Score based on document profile attributes
        score += profile.technical_depth * 0.3
        score += profile.implementation_readiness * 0.3
        score += profile.business_relevance * 0.2
        
        # Score based on query analysis
        query_lower = analysis.original_query.lower()
        doc_content_lower = doc.page_content.lower()
        
        # Keyword matching
        for keyword in analysis.keywords:
            if keyword.lower() in doc_content_lower:
                score += 0.1
        
        # Technical entity matching
        for entity_type, entities in analysis.technical_entities.items():
            for entity in entities:
                if entity.lower() in doc_content_lower:
                    score += 0.2
        
        return score

# ============================================================================
# FLASK APP FOR AGENT
# ============================================================================

def create_agent_app(chatbot: ArchBotAgent) -> Flask:
    """Create minimal Flask application for the agent"""
    app = Flask(__name__)
    CORS(app)
    
    @app.route('/')
    def index():
        return render_template_string(AGENT_TEMPLATE)
    
    @app.route('/api/chat', methods=['POST'])
    def chat():
        try:
            data = request.json
            query = data.get('query', '')
            session_id = data.get('session_id', request.remote_addr)
            
            if not query:
                return jsonify({'success': False, 'error': 'No query provided'}), 400
            
            result = chatbot.agent_search_and_respond(query, session_id)
            return jsonify(result)
        
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/health')
    def health():
        return jsonify({'status': 'healthy', 'service': 'ArchBot Agent'})
    
    return app

# ============================================================================
# COMPACT CORNER CHATBOT TEMPLATE
# ============================================================================

AGENT_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>ArchBot Agent</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Red+Hat+Text:wght@300;400;500;600;700&display=swap');
        
        * { 
            margin: 0; 
            padding: 0; 
            box-sizing: border-box; 
        }
        
        body { 
            font-family: "Red Hat Text", sans-serif;
            background: #f0f2f5;
            height: 100vh;
            padding: 20px;
            overflow: hidden;
        }
        
        /* Chat Widget Container */
        .chat-widget {
            position: fixed;
            bottom: 20px;
            right: 20px;
            width: 350px;
            height: 500px;
            background: white;
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
            display: flex;
            flex-direction: column;
            z-index: 1000;
            border: 1px solid #e0e0e0;
            overflow: hidden;
        }
        
        /* Chat Header */
        .chat-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            border-radius: 20px 20px 0 0;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        
        .chat-header h3 {
            font-size: 1.1em;
            font-weight: 600;
            margin: 0;
        }
        
        .chat-header .status {
            font-size: 0.8em;
            opacity: 0.9;
        }
        
        .minimize-btn {
            background: rgba(255, 255, 255, 0.2);
            border: none;
            color: white;
            width: 30px;
            height: 30px;
            border-radius: 50%;
            cursor: pointer;
            font-size: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: background 0.3s;
        }
        
        .minimize-btn:hover {
            background: rgba(255, 255, 255, 0.3);
        }
        
        /* Messages Area */
        .messages-area {
            flex: 1;
            overflow-y: auto;
            padding: 15px;
            background: #fafafa;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        
        .message {
            padding: 12px 15px;
            border-radius: 18px;
            max-width: 85%;
            word-wrap: break-word;
            font-size: 0.85em;
            line-height: 1.4;
            animation: slideIn 0.3s ease-out;
        }
        
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(15px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .user-message {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            align-self: flex-end;
            border-bottom-right-radius: 5px;
        }
        
        .bot-message {
            background: white;
            color: #333;
            align-self: flex-start;
            border: 1px solid #e0e0e0;
            border-bottom-left-radius: 5px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        .welcome-message {
            background: #e8f4fd;
            border: 1px solid #b3d9ff;
            color: #1565c0;
            padding: 12px 15px;
            border-radius: 12px;
            font-size: 0.8em;
            margin-bottom: 10px;
        }
        
        .welcome-message h4 {
            margin-bottom: 6px;
            font-size: 0.9em;
        }
        
        .welcome-message ul {
            margin: 6px 0;
            padding-left: 16px;
        }
        
        .welcome-message li {
            margin: 2px 0;
            font-size: 0.75em;
        }
        
        /* Input Area */
        .input-area {
            padding: 15px;
            background: white;
            border-top: 1px solid #e0e0e0;
            border-radius: 0 0 20px 20px;
        }
        
        .input-container {
            display: flex;
            gap: 8px;
            align-items: center;
        }
        
        .message-input {
            flex: 1;
            padding: 10px 15px;
            border: 1px solid #ddd;
            border-radius: 25px;
            font-size: 0.85em;
            outline: none;
            transition: border-color 0.3s;
            font-family: inherit;
        }
        
        .message-input:focus {
            border-color: #667eea;
        }
        
        .send-button {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: transform 0.2s;
            font-size: 16px;
        }
        
        .send-button:hover {
            transform: scale(1.05);
        }
        
        .send-button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        /* Typing Indicator */
        .typing-indicator {
            padding: 10px 15px;
            background: white;
            border: 1px solid #e0e0e0;
            border-radius: 18px;
            align-self: flex-start;
            border-bottom-left-radius: 5px;
            display: none;
            font-size: 0.8em;
            color: #666;
        }
        
        .typing-dots {
            display: inline-flex;
            gap: 3px;
            margin-right: 8px;
        }
        
        .typing-dots span {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #667eea;
            animation: typing 1.4s infinite both;
        }
        
        .typing-dots span:nth-child(1) { animation-delay: -0.32s; }
        .typing-dots span:nth-child(2) { animation-delay: -0.16s; }
        .typing-dots span:nth-child(3) { animation-delay: 0s; }
        
        @keyframes typing {
            0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
            40% { transform: scale(1.2); opacity: 1; }
        }
        
        /* Spell Correction */
        .spell-correction {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 8px 12px;
            border-radius: 12px;
            font-size: 0.75em;
            margin-bottom: 8px;
        }
        
        /* Minimized State */
        .chat-widget.minimized {
            height: 60px;
            width: 200px;
        }
        
        .chat-widget.minimized .messages-area,
        .chat-widget.minimized .input-area {
            display: none;
        }
        
        .chat-widget.minimized .chat-header {
            border-radius: 20px;
            cursor: pointer;
        }
        
        /* Scrollbar */
        .messages-area::-webkit-scrollbar {
            width: 4px;
        }
        
        .messages-area::-webkit-scrollbar-track {
            background: transparent;
        }
        
        .messages-area::-webkit-scrollbar-thumb {
            background: #ccc;
            border-radius: 2px;
        }
        
        .messages-area::-webkit-scrollbar-thumb:hover {
            background: #bbb;
        }
        
        /* Responsive for smaller screens */
        @media (max-width: 768px) {
            .chat-widget {
                width: 300px;
                height: 450px;
                bottom: 10px;
                right: 10px;
            }
            
            .chat-widget.minimized {
                width: 180px;
            }
        }
        
        /* Demo background pattern */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: linear-gradient(45deg, #f0f2f5 25%, transparent 25%), 
                        linear-gradient(-45deg, #f0f2f5 25%, transparent 25%), 
                        linear-gradient(45deg, transparent 75%, #f0f2f5 75%), 
                        linear-gradient(-45deg, transparent 75%, #f0f2f5 75%);
            background-size: 20px 20px;
            background-position: 0 0, 0 10px, 10px -10px, -10px 0px;
            opacity: 0.1;
            z-index: -1;
        }
        
        .demo-content {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            color: #666;
            font-size: 1.2em;
            z-index: 1;
        }
        
        .demo-content h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            color: #333;
        }
        
        .demo-content p {
            font-size: 1em;
            opacity: 0.7;
        }
    </style>
</head>
<body>
    <!-- Demo page content -->
    <div class="demo-content">
        <h1>Your Website</h1>
        <p>ArchBot Agent is ready in the corner →</p>
    </div>
    
    <!-- Corner Chat Widget -->
    <div class="chat-widget" id="chatWidget">
        <div class="chat-header" id="chatHeader">
            <div>
                <h3>🤖 ArchBot</h3>
                <div class="status">Architecture Assistant</div>
            </div>
            <button class="minimize-btn" id="minimizeBtn">−</button>
        </div>
        
        <div class="messages-area" id="messagesArea">
            <div class="welcome-message">
                <h4>👋 Hi! I'm ArchBot</h4>
                <p>I can help you with:</p>
                <ul>
                    <li>Architecture patterns</li>
                    <li>Technology demos</li>
                    <li>Best practices</li>
                    <li>Implementation guides</li>
                </ul>
            </div>
        </div>
        
        <div class="typing-indicator" id="typingIndicator">
            <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
            Thinking...
        </div>
        
        <div class="input-area" id="inputArea">
            <div class="input-container">
                <input type="text" id="messageInput" class="message-input" 
                       placeholder="Ask about architecture..." 
                       autocomplete="off">
                <button id="sendButton" class="send-button">▶</button>
            </div>
        </div>
    </div>

    <script>
        const sessionId = Math.random().toString(36).substring(7);
        let isMinimized = false;
        
        // DOM elements
        const chatWidget = document.getElementById('chatWidget');
        const chatHeader = document.getElementById('chatHeader');
        const minimizeBtn = document.getElementById('minimizeBtn');
        const messagesArea = document.getElementById('messagesArea');
        const inputArea = document.getElementById('inputArea');
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');
        const typingIndicator = document.getElementById('typingIndicator');
        
        // Minimize/Maximize functionality
        minimizeBtn.addEventListener('click', toggleMinimize);
        chatHeader.addEventListener('click', function(e) {
            if (isMinimized && e.target !== minimizeBtn) {
                toggleMinimize();
            }
        });
        
        function toggleMinimize() {
            isMinimized = !isMinimized;
            chatWidget.classList.toggle('minimized', isMinimized);
            minimizeBtn.textContent = isMinimized ? '+' : '−';
            
            if (!isMinimized) {
                setTimeout(() => messageInput.focus(), 100);
            }
        }
        
        // Message handling
        function addMessage(content, isUser = false, corrections = []) {
            // Add spell correction notice if needed
            if (corrections && corrections.length > 0) {
                const correctionDiv = document.createElement('div');
                correctionDiv.className = 'spell-correction';
                correctionDiv.innerHTML = `📝 Corrected: ${corrections.map(c => `"${c.original}" → "${c.corrected}"`).join(', ')}`;
                messagesArea.appendChild(correctionDiv);
            }
            
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
            
            if (isUser) {
                messageDiv.textContent = content;
            } else {
                // Parse basic formatting
                content = content.replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>');
                content = content.replace(/\\*(.*?)\\*/g, '<em>$1</em>');
                content = content.replace(/\\n/g, '<br>');
                messageDiv.innerHTML = content;
            }
            
            messagesArea.appendChild(messageDiv);
            messagesArea.scrollTop = messagesArea.scrollHeight;
        }
        
        function showTyping() {
            typingIndicator.style.display = 'block';
            messagesArea.scrollTop = messagesArea.scrollHeight;
        }
        
        function hideTyping() {
            typingIndicator.style.display = 'none';
        }
        
        async function sendMessage() {
            const query = messageInput.value.trim();
            if (!query) return;
            
            // Expand if minimized
            if (isMinimized) {
                toggleMinimize();
            }
            
            // Disable input
            messageInput.disabled = true;
            sendButton.disabled = true;
            sendButton.textContent = '⏳';
            
            // Add user message
            addMessage(query, true);
            messageInput.value = '';
            
            // Show typing indicator
            showTyping();
            
            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query, session_id: sessionId })
                });
                
                const result = await response.json();
                
                hideTyping();
                
                if (result.success) {
                    addMessage(result.response, false, result.corrections);
                } else {
                    addMessage(`❌ Error: ${result.error || 'Unknown error'}`);
                }
            } catch (error) {
                hideTyping();
                addMessage(`❌ Network error: ${error.message}`);
            }
            
            // Re-enable input
            messageInput.disabled = false;
            sendButton.disabled = false;
            sendButton.textContent = '▶';
            messageInput.focus();
        }
        
        // Event listeners
        sendButton.addEventListener('click', sendMessage);
        messageInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
        
        // Auto-focus when expanded
        setTimeout(() => {
            if (!isMinimized) {
                messageInput.focus();
            }
        }, 500);
        
        // Prevent widget from being draggable accidentally
        chatWidget.addEventListener('dragstart', function(e) {
            e.preventDefault();
        });
    </script>
</body>
</html>
'''

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def find_latest_vectordb(base_path: str = "./vectordb") -> Optional[tuple]:
    """Find the latest vector database"""
    try:
        if not os.path.exists(base_path):
            return None
        
        # Look for collection directories
        collections = []
        for item in os.listdir(base_path):
            collection_path = os.path.join(base_path, item)
            if os.path.isdir(collection_path):
                collections.append((collection_path, item))
        
        if not collections:
            return None
        
        # Sort by creation time (latest first) based on directory name timestamp
        collections.sort(key=lambda x: x[1], reverse=True)
        
        # Return the latest collection
        return collections[0]
    
    except Exception as e:
        print(f"Error finding vector database: {e}")
        return None

def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='ArchBot Agent - Compact Side-Screen Assistant')
    parser.add_argument('--database', default='./vectordb', help='Path to vector database')
    parser.add_argument('--port', type=int, default=5001, help='Port for Flask server')
    parser.add_argument('--host', default='localhost', help='Host for Flask server')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    # Load settings
    try:
        settings = Settings()
        api_key = settings.gemini_api_key
        
        if not api_key:
            print("❌ GEMINI_API_KEY not found in environment variables")
            print("Please set your API key in the .env file")
            return
        
        print("🔑 API key loaded successfully")
    except Exception as e:
        print(f"❌ Error loading settings: {e}")
        return
    
    # Find vector database
    db_info = find_latest_vectordb(args.database)
    if not db_info:
        print(f"❌ No vector database found at {args.database}")
        print("Please run Create_VectorDB_Enhanced.py first")
        return
    
    db_path, collection_name = db_info
    print(f"📊 Found vector database: {collection_name}")
    
    # Initialize the agent
    try:
        print("🚀 Starting ArchBot Agent...")
        chatbot = ArchBotAgent(db_path, collection_name, api_key)
        
        # Create Flask app
        app = create_agent_app(chatbot)
        
        print(f"✅ ArchBot Agent ready!")
        print(f"🌐 Open: http://{args.host}:{args.port}")
        print(f"💬 Compact interface optimized for side-screen usage")
        print("🔄 Press Ctrl+C to stop")
        
        # Run the app
        app.run(host=args.host, port=args.port, debug=args.debug)
        
    except KeyboardInterrupt:
        print("\n👋 ArchBot Agent stopped")
    except Exception as e:
        print(f"❌ Error starting agent: {e}")

if __name__ == "__main__":
    main() 