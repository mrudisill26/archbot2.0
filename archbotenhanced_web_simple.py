"""
Simple Web Interface for Enhanced ArchBotTwo

A web interface that uses your existing Enhanced ArchBotTwo system
without complex dependencies.
"""

import os
import sys
import argparse
import glob
import json
import time
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple
import hashlib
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

try:
    import chainlit as cl
    CHAINLIT_AVAILABLE = True
except ImportError:
    CHAINLIT_AVAILABLE = False
    print("⚠️  Chainlit not available. Flask-only mode.")

# ============================================================================
# USER PROFILING FOR PERSONALIZED RECOMMENDATIONS
# ============================================================================

class UserProfiler:
    """Analyzes user query history to build interest profiles for personalized recommendations"""
    
    def __init__(self):
        self.technical_keywords = {
            'container_ecosystem': ['kubernetes', 'docker', 'podman', 'containerd', 'openshift', 'helm'],
            'development_tools': ['ansible', 'terraform', 'jenkins', 'git', 'cicd', 'pipeline'],
            'cloud_platforms': ['aws', 'azure', 'gcp', 'openstack', 'cloud'],
            'databases': ['postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch'],
            'monitoring': ['prometheus', 'grafana', 'monitoring', 'logging', 'observability'],
            'security': ['security', 'authentication', 'authorization', 'ssl', 'tls'],
            'networking': ['network', 'vpc', 'firewall', 'load balancer', 'proxy'],
            'storage': ['storage', 'volume', 'backup', 'persistence'],
            'microservices': ['microservices', 'service mesh', 'istio', 'api gateway'],
            'architecture': ['architecture', 'design pattern', 'best practices', 'blueprint']
        }
        
    def analyze_user_interests(self, conversation_history: List[Dict[str, Any]]) -> Dict[str, float]:
        """Analyze user's conversation history to identify technical interests"""
        if not conversation_history:
            return {}
        
        # Count mentions of technical topics
        interest_scores = {}
        total_queries = len(conversation_history)
        
        for exchange in conversation_history:
            query = exchange.get('query', '').lower()
            
            for category, keywords in self.technical_keywords.items():
                for keyword in keywords:
                    if keyword in query:
                        interest_scores[category] = interest_scores.get(category, 0) + 1
        
        # Normalize scores (percentage of queries mentioning each category)
        normalized_scores = {}
        for category, count in interest_scores.items():
            normalized_scores[category] = count / total_queries
        
        # Sort by interest level (highest first)
        return dict(sorted(normalized_scores.items(), key=lambda x: x[1], reverse=True))
    
    def get_user_technical_focus(self, conversation_history: List[Dict[str, Any]]) -> List[str]:
        """Get user's top technical interests as a list"""
        interests = self.analyze_user_interests(conversation_history)
        # Return top 3 interests with score > 0.2 (mentioned in >20% of queries)
        return [category for category, score in interests.items() if score > 0.2][:3]
    
    def score_document_for_user(self, doc: Document, user_interests: Dict[str, float]) -> float:
        """Score a document based on user interests"""
        if not user_interests:
            return 0.0
        
        doc_content = doc.page_content.lower()
        doc_title = doc.metadata.get('title', '').lower()
        doc_filename = doc.metadata.get('filename', '').lower()
        
        # Combine all document text for analysis
        combined_text = f"{doc_content} {doc_title} {doc_filename}"
        
        total_score = 0.0
        
        for category, interest_score in user_interests.items():
            if category in self.technical_keywords:
                category_score = 0.0
                for keyword in self.technical_keywords[category]:
                    if keyword in combined_text:
                        category_score += 1
                
                # Multiply by user's interest level in this category
                total_score += category_score * interest_score
        
        return total_score
    
    def generate_personalized_suggestions(self, conversation_history: List[Dict[str, Any]], 
                                         validation_callback=None) -> List[Dict[str, str]]:
        """Generate personalized suggestions based on user's query history with result validation"""
        if not conversation_history:
            return self._get_default_suggestions()
        
        # Get user interests
        user_interests = self.analyze_user_interests(conversation_history)
        
        # Get the last query to understand current context
        last_query = conversation_history[-1].get('query', '').lower() if conversation_history else ""
        
        suggestions = []
        
        # Generate suggestions based on top interests and last query
        for category, score in list(user_interests.items())[:3]:  # Top 3 interests
            if category == 'container_ecosystem':
                if 'openshift' in last_query:
                    suggestions.extend([
                        {"text": "Show me OpenShift best practices", "icon": "🏗️"},
                        {"text": "I want a kubernetes demo", "icon": "🎯"},
                        {"text": "How to deploy containers?", "icon": "🚀"}
                    ])
                elif 'kubernetes' in last_query:
                    suggestions.extend([
                        {"text": "Show me container security", "icon": "🔒"},
                        {"text": "Kubernetes monitoring setup", "icon": "📊"},
                        {"text": "Compare Docker vs Podman", "icon": "⚖️"}
                    ])
                else:
                    suggestions.extend([
                        {"text": "I want a kubernetes demo", "icon": "🎯"},
                        {"text": "Show me container patterns", "icon": "🏗️"}
                    ])
                    
            elif category == 'development_tools':
                if 'ansible' in last_query:
                    suggestions.extend([
                        {"text": "Show me automation best practices", "icon": "🤖"},
                        {"text": "I want a terraform demo", "icon": "🏗️"},
                        {"text": "How to implement CI/CD?", "icon": "🔄"}
                    ])
                elif 'openshift' in last_query:
                    suggestions.extend([
                        {"text": "Give me an ansible demo", "icon": "🎯"},
                        {"text": "Show me automation features", "icon": "⚙️"},
                        {"text": "DevOps best practices", "icon": "🔧"}
                    ])
                else:
                    suggestions.extend([
                        {"text": "I want an ansible demo", "icon": "🎯"},
                        {"text": "CI/CD pipeline setup", "icon": "🔄"}
                    ])
                    
            elif category == 'cloud_platforms':
                suggestions.extend([
                    {"text": "Show me cloud migration", "icon": "☁️"},
                    {"text": "Multi-cloud strategies", "icon": "🌐"},
                    {"text": "Cloud security patterns", "icon": "🔒"}
                ])
                
            elif category == 'monitoring':
                suggestions.extend([
                    {"text": "Prometheus setup guide", "icon": "📊"},
                    {"text": "Show me observability", "icon": "👁️"},
                    {"text": "Monitoring best practices", "icon": "📈"}
                ])
                
            elif category == 'security':
                suggestions.extend([
                    {"text": "Container security demo", "icon": "🔒"},
                    {"text": "Authentication patterns", "icon": "🔐"},
                    {"text": "Security best practices", "icon": "🛡️"}
                ])
        
        # Limit to 6 suggestions initially (we'll validate and filter)
        unique_suggestions = []
        seen_texts = set()
        for suggestion in suggestions:
            if suggestion["text"] not in seen_texts:
                unique_suggestions.append(suggestion)
                seen_texts.add(suggestion["text"])
                if len(unique_suggestions) >= 6:
                    break
        
        # If no suggestions generated, use defaults
        if not unique_suggestions:
            unique_suggestions = self._get_default_suggestions()
        
        # Validate suggestions if callback provided
        if validation_callback:
            validated_suggestions = self._validate_suggestions(unique_suggestions, validation_callback)
            return validated_suggestions[:4] if validated_suggestions else self._get_default_suggestions()
        
        return unique_suggestions[:4]
    
    def _validate_suggestions(self, suggestions: List[Dict[str, str]], 
                            validation_callback) -> List[Dict[str, str]]:
        """Validate suggestions by checking if they return results"""
        validated_suggestions = []
        
        for suggestion in suggestions:
            query = suggestion["text"]
            
            try:
                # Test if query returns any results
                results = validation_callback(query)
                
                # If query returns results, keep the suggestion
                if results and len(results) > 0:
                    validated_suggestions.append(suggestion)
                else:
                    print(f"🚫 Filtering out suggestion with no results: '{query}'")
                    
            except Exception as e:
                # If validation fails, skip this suggestion
                print(f"⚠️ Validation error for suggestion '{query}': {str(e)}")
                continue
        
        return validated_suggestions
    
    def _get_default_suggestions(self) -> List[Dict[str, str]]:
        """Get default suggestions for new users"""
        return [
            {"text": "I want a demo for kubernetes deployment", "icon": "🎯"},
            {"text": "What are microservices best practices?", "icon": "📋"},
            {"text": "How do I implement CI/CD pipeline?", "icon": "🔄"},
            {"text": "Compare Docker vs Podman", "icon": "⚖️"}
        ]

# ============================================================================
# SPELL CHECKER
# ============================================================================

class SpellChecker:
    """Simple spell checker for technical terms"""
    
    def __init__(self):
        # Common technical terms and their correct spellings
        self.tech_dictionary = {
            'kubernetes': ['kuberntetes', 'kuberntes', 'kubernete', 'kuberentes', 'kubernetis', 'kuberneties', 'kubernates'],
            'ansible': ['anible', 'ansble', 'ansibel', 'ansibul', 'ansibl', 'ansable'],
            'docker': ['doker', 'docker', 'dokcer', 'dockerr', 'dockr'],
            'openshift': ['openshift', 'openshit', 'openshift', 'openshft', 'openshift'],
            'terraform': ['teraform', 'terraform', 'terrafor', 'terraforms'],
            'jenkins': ['jenkin', 'jenkins', 'jenkis', 'jenkns'],
            'nginx': ['nginx', 'nginix', 'ngnix', 'ngiinx'],
            'apache': ['apach', 'apache', 'apachi', 'apace'],
            'mysql': ['mysql', 'mysq', 'mysqi', 'myqsl'],
            'postgres': ['postgres', 'postgre', 'postres', 'postgress'],
            'redis': ['redis', 'rediss', 'reddis', 'redeis'],
            'mongodb': ['mongodb', 'mongod', 'mongodv', 'mongodbb'],
            'microservices': ['microservice', 'microservices', 'micorservices', 'microservise'],
            'architecture': ['architeture', 'architecture', 'archetecture', 'architectur'],
            'container': ['container', 'containr', 'contaner', 'contaier'],
            'deployment': ['deployment', 'deploymet', 'deploymnt', 'deplpoyment'],
            'monitoring': ['monitoring', 'monitering', 'monitorng', 'monitirng'],
            'security': ['security', 'secuity', 'securty', 'securit'],
            'network': ['network', 'netwrok', 'netowrk', 'nework'],
            'database': ['database', 'databse', 'dataase', 'datbase'],
            'pipeline': ['pipeline', 'pipline', 'pipleine', 'pipelin'],
            'orchestration': ['orchestration', 'orchestraton', 'orchestrtion', 'orchestraion'],
            'authentication': ['authentication', 'authetication', 'authentification', 'authenticationn'],
            'authorization': ['authorization', 'authorisation', 'authoruzation', 'authorizaton'],
            'configuration': ['configuration', 'configration', 'configuraton', 'configuartion'],
            'integration': ['integration', 'integrtion', 'integraion', 'integrations'],
            'automation': ['automation', 'automtion', 'automatoin', 'automaton'],
            'scalability': ['scalability', 'scalabilty', 'scalabiltiy', 'scalabilit'],
            'availability': ['availability', 'availabilty', 'availablity', 'availabilit'],
            'performance': ['performance', 'performnce', 'performace', 'perormance'],
            'optimization': ['optimization', 'optimizaton', 'optimizaion', 'optimiztion'],
            'compliance': ['compliance', 'complianc', 'complianse', 'compliace'],
            'governance': ['governance', 'govrnance', 'governace', 'governanse'],
            'repository': ['repository', 'repositry', 'repositoy', 'repositor'],
            'framework': ['framework', 'framewor', 'framwork', 'framewrok'],
            'service': ['service', 'servic', 'servise', 'servce'],
            'application': ['application', 'applicaton', 'applicaion', 'applicatin'],
            'platform': ['platform', 'platfrom', 'platfor', 'platfrm'],
            'environment': ['environment', 'environmnt', 'enviromnet', 'environmet'],
            'development': ['development', 'developmnt', 'developement', 'developmet'],
            'infrastructure': ['infrastructure', 'infrastructur', 'infrastucture', 'infrastrcture'],
            'provisioning': ['provisioning', 'provisionng', 'provisionig', 'provisiong'],
            'virtualization': ['virtualization', 'virtualizaton', 'virtualizaion', 'virtualiztion'],
            'workload': ['workload', 'worklod', 'worklaod', 'workoad'],
            'cluster': ['cluster', 'cluste', 'clustr', 'cluser'],
            'namespace': ['namespace', 'namespac', 'namspace', 'namesace'],
            'ingress': ['ingress', 'ingres', 'ingrss', 'ingres'],
            'egress': ['egress', 'egres', 'egrss', 'egres'],
            'firewall': ['firewall', 'firewal', 'firwall', 'fiewall'],
            'load balancer': ['load balancer', 'loadbalancer', 'load balaner', 'load balancr'],
            'api gateway': ['api gateway', 'apigateway', 'api gatway', 'api gatewy'],
            'message queue': ['message queue', 'messagequeue', 'mesage queue', 'message que'],
            'event driven': ['event driven', 'eventdriven', 'event drven', 'event drivin'],
            'serverless': ['serverless', 'serverles', 'serveless', 'serverles'],
            'continuous integration': ['continuous integration', 'continous integration', 'continuos integration', 'continous integraton'],
            'continuous deployment': ['continuous deployment', 'continous deployment', 'continuos deployment', 'continous deploymet'],
            'devops': ['devops', 'devps', 'devop', 'devops'],
            'cicd': ['cicd', 'ci/cd', 'ci-cd', 'cicd'],
            'hybrid cloud': ['hybrid cloud', 'hybridcloud', 'hybrid clou', 'hybrid clud'],
            'multi cloud': ['multi cloud', 'multicloud', 'multi clou', 'multi clud'],
            'edge computing': ['edge computing', 'edgecomputing', 'edge computng', 'edge compuing'],
            'machine learning': ['machine learning', 'machinelearning', 'machine learng', 'machine learing'],
            'artificial intelligence': ['artificial intelligence', 'artificialintelligence', 'artificial inteligence', 'artificial intelligenc'],
            'blockchain': ['blockchain', 'blockchian', 'blockchin', 'blokchain'],
            'serverless': ['serverless', 'serverles', 'serveless', 'serverles'],
            'microservice': ['microservice', 'microservic', 'microservise', 'micorservice'],
            'container': ['container', 'containr', 'contaner', 'contaier'],
            'orchestration': ['orchestration', 'orchestraton', 'orchestrtion', 'orchestraion'],
            'service mesh': ['service mesh', 'servicemesh', 'service msh', 'service mes'],
            'istio': ['istio', 'istio', 'istio', 'istio'],
            'consul': ['consul', 'consol', 'consol', 'consul'],
            'vault': ['vault', 'valt', 'vaul', 'vault'],
            'etcd': ['etcd', 'etcd', 'etcd', 'etcd'],
            'prometheus': ['prometheus', 'prometheus', 'prometheu', 'promethus'],
            'grafana': ['grafana', 'grafan', 'grafana', 'grafna'],
            'elasticsearch': ['elasticsearch', 'elasticsearch', 'elasticsearc', 'elasticsearch'],
            'kibana': ['kibana', 'kibana', 'kiban', 'kibna'],
            'logstash': ['logstash', 'logstash', 'logstsh', 'logstash'],
            'fluentd': ['fluentd', 'fluent', 'fluentd', 'fluend'],
            'jaeger': ['jaeger', 'jaeger', 'jaege', 'jaegr'],
            'zipkin': ['zipkin', 'zipkin', 'zipkn', 'zipkin'],
            'helm': ['helm', 'helm', 'hel', 'helm'],
            'kustomize': ['kustomize', 'kustomize', 'kustomiz', 'kustomize'],
            'gitlab': ['gitlab', 'gitlab', 'gitlb', 'gitlb'],
            'github': ['github', 'github', 'githb', 'githb'],
            'bitbucket': ['bitbucket', 'bitbucket', 'bitbucke', 'bitbucket'],
            'nexus': ['nexus', 'nexus', 'nexs', 'nexu'],
            'artifactory': ['artifactory', 'artifactory', 'artifactoy', 'artifactory'],
            'sonarqube': ['sonarqube', 'sonarqube', 'sonarqub', 'sonarqube'],
            'jira': ['jira', 'jira', 'jir', 'jira'],
            'confluence': ['confluence', 'confluence', 'confluenc', 'confluence'],
            'slack': ['slack', 'slack', 'slac', 'slack'],
            'teams': ['teams', 'teams', 'team', 'teams'],
            'webhook': ['webhook', 'webhook', 'webhok', 'webhook'],
            'restful': ['restful', 'restful', 'restfl', 'restful'],
            'graphql': ['graphql', 'graphql', 'graphq', 'graphql'],
            'json': ['json', 'json', 'jsn', 'json'],
            'yaml': ['yaml', 'yaml', 'yml', 'yaml'],
            'xml': ['xml', 'xml', 'xm', 'xml'],
            'oauth': ['oauth', 'oauth', 'oaut', 'oauth'],
            'openid': ['openid', 'openid', 'openi', 'openid'],
            'saml': ['saml', 'saml', 'sam', 'saml'],
            'ldap': ['ldap', 'ldap', 'lda', 'ldap'],
            'ssl': ['ssl', 'ssl', 'sl', 'ssl'],
            'tls': ['tls', 'tls', 'tl', 'tls'],
            'https': ['https', 'https', 'http', 'https'],
            'tcp': ['tcp', 'tcp', 'tc', 'tcp'],
            'udp': ['udp', 'udp', 'ud', 'udp'],
            'dns': ['dns', 'dns', 'dn', 'dns'],
            'dhcp': ['dhcp', 'dhcp', 'dhc', 'dhcp'],
            'vpn': ['vpn', 'vpn', 'vp', 'vpn'],
            'ssh': ['ssh', 'ssh', 'sh', 'ssh'],
            'ftp': ['ftp', 'ftp', 'ft', 'ftp'],
            'smtp': ['smtp', 'smtp', 'smt', 'smtp'],
            'imap': ['imap', 'imap', 'ima', 'imap'],
            'pop3': ['pop3', 'pop3', 'pop', 'pop3'],
            'http': ['http', 'http', 'htt', 'http'],
            'rest': ['rest', 'rest', 'res', 'rest'],
            'soap': ['soap', 'soap', 'soa', 'soap'],
            'grpc': ['grpc', 'grpc', 'grc', 'grpc'],
            'amqp': ['amqp', 'amqp', 'amq', 'amqp'],
            'mqtt': ['mqtt', 'mqtt', 'mqt', 'mqtt'],
            'kafka': ['kafka', 'kafka', 'kafk', 'kafka'],
            'rabbitmq': ['rabbitmq', 'rabbitmq', 'rabbitm', 'rabbitmq'],
            'activemq': ['activemq', 'activemq', 'activem', 'activemq'],
            'nats': ['nats', 'nats', 'nat', 'nats'],
            'pulsar': ['pulsar', 'pulsar', 'pulsa', 'pulsar'],
            'spark': ['spark', 'spark', 'spar', 'spark'],
            'hadoop': ['hadoop', 'hadoop', 'hadoo', 'hadoop'],
            'hive': ['hive', 'hive', 'hiv', 'hive'],
            'cassandra': ['cassandra', 'cassandra', 'cassandr', 'cassandra'],
            'couchdb': ['couchdb', 'couchdb', 'couchd', 'couchdb'],
            'dynamodb': ['dynamodb', 'dynamodb', 'dynamo', 'dynamodb'],
            'neo4j': ['neo4j', 'neo4j', 'neo4', 'neo4j'],
            'influxdb': ['influxdb', 'influxdb', 'influx', 'influxdb'],
            'memcached': ['memcached', 'memcached', 'memcache', 'memcached'],
            'hazelcast': ['hazelcast', 'hazelcast', 'hazelcas', 'hazelcast']
        }
        # Build reverse lookup for quick correction
        self.correction_map = {}
        for correct, typos in self.tech_dictionary.items():
            for typo in typos:
                self.correction_map[typo.lower()] = correct
    
    def check_word(self, word: str) -> Optional[str]:
        """Check if a word is misspelled and return correction if found"""
        word_lower = word.lower()
        
        # Direct lookup for common typos
        if word_lower in self.correction_map:
            return self.correction_map[word_lower]
        
        # Fuzzy matching for similar words
        return self._fuzzy_match(word_lower)
    
    def _fuzzy_match(self, word: str) -> Optional[str]:
        """Find the best match using fuzzy string matching"""
        best_match = None
        best_score = 0.0
        min_score = 0.8  # Minimum similarity threshold
        
        for correct_word in self.tech_dictionary.keys():
            # Calculate similarity ratio
            score = SequenceMatcher(None, word, correct_word).ratio()
            
            if score > best_score and score >= min_score:
                best_score = score
                best_match = correct_word
        
        return best_match
    
    def check_and_correct_query(self, query: str) -> Dict[str, Any]:
        """Check entire query for misspellings and return corrections"""
        words = query.split()
        corrections = {}
        corrected_words = []
        has_corrections = False
        
        for word in words:
            # Clean word (remove punctuation for checking)
            clean_word = word.strip('.,!?;:()[]{}"\'-').lower()
            
            if clean_word:
                correction = self.check_word(clean_word)
                if correction and correction != clean_word:
                    corrections[clean_word] = correction
                    # Replace the word in the original casing context
                    corrected_word = word.replace(clean_word, correction)
                    corrected_words.append(corrected_word)
                    has_corrections = True
                else:
                    corrected_words.append(word)
            else:
                corrected_words.append(word)
        
        result = {
            'original_query': query,
            'corrected_query': ' '.join(corrected_words),
            'corrections': corrections,
            'has_corrections': has_corrections
        }
        
        return result


class ArchBotWeb(ArchBotTwoEnhanced):
    """Simple web wrapper for Enhanced ArchBotTwo with conversation memory"""
    
    def __init__(self, db_path: str, collection_name: str, api_key: str):
        super().__init__(db_path, collection_name, api_key)
        self.session_data = {}
        self.max_conversation_history = 10  # Keep last 10 exchanges
        self.spell_checker = SpellChecker()
        self.user_profiler = UserProfiler()
        print(f"🌐 Simple Web Interface Ready with Conversation Memory & Personalization!")
    
    def web_search_and_respond(self, query: str, session_id: str = "default") -> Dict[str, Any]:
        """Web-friendly search and response with conversation memory"""
        start_time = time.time()
        
        try:
            # Initialize session if needed
            if session_id not in self.session_data:
                self.session_data[session_id] = {
                    'query_count': 0,
                    'history': [],
                    'context': ""
                }
            
            session = self.session_data[session_id]
            
            # Use conversation-aware search
            response = self.search_and_respond_with_memory(query, session)
            response_time = time.time() - start_time
            
            # Update session
            session['query_count'] += 1
            session['history'].append({
                'query': query,
                'response': response,
                'timestamp': time.time()
            })
            
            # Keep only recent history
            if len(session['history']) > self.max_conversation_history:
                session['history'] = session['history'][-self.max_conversation_history:]
            
            return {
                'success': True,
                'response': response,
                'session_id': session_id,
                'query_count': session['query_count'],
                'response_time': response_time
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'response': f"❌ Error: {str(e)}"
            }
    
    def search_and_respond_with_memory(self, query: str, session: Dict[str, Any]) -> str:
        """Enhanced search with conversation memory"""
        try:
            # Check for spelling errors and corrections
            spell_result = self.spell_checker.check_and_correct_query(query)
            
            # Use corrected query for search if corrections were found
            search_query = spell_result['corrected_query'] if spell_result['has_corrections'] else query
            
            # Build conversation context
            conversation_context = self._build_conversation_context(session['history'])
            
            # Check if this is a follow-up question
            is_followup = self._is_followup_question(query, session['history'])
            
            # Check if this is a demo summary request
            is_demo_summary = self._is_demo_summary_request(query, session['history'])
            
            # Handle demo summary requests specially
            if is_demo_summary:
                return self._handle_demo_summary_request(query, session['history'])
            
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
            
            # Generate response with conversation context and personalization
            response = self._generate_conversational_response(
                search_query, analysis, sourceable_docs, reference_only_docs, 
                conversation_context, is_followup, session['history']
            )
            
            # Silent spelling correction - no notification to user
            if spell_result['has_corrections']:
                # Corrections were made silently, no notification needed
                pass
            
            return response
            
        except Exception as e:
            return f"❌ Error processing query: {str(e)}"
    
    def _build_conversation_context(self, history: List[Dict[str, Any]]) -> str:
        """Build conversation context from history"""
        if not history:
            return ""
        
        context_parts = []
        recent_history = history[-3:]  # Last 3 exchanges
        
        for i, exchange in enumerate(recent_history):
            context_parts.append(f"Previous Query {i+1}: {exchange['query']}")
            context_parts.append(f"Previous Response {i+1}: {exchange['response'][:200]}...")
        
        return "\n".join(context_parts)
    
    def _is_followup_question(self, query: str, history: List[Dict[str, Any]]) -> bool:
        """Detect if this is a follow-up question"""
        if not history:
            return False
        
        followup_indicators = [
            'that', 'this', 'it', 'them', 'those', 'these',
            'more about', 'tell me more', 'explain further',
            'what about', 'how about', 'can you also',
            'another', 'different', 'alternative',
            'yes', 'no', 'continue', 'go on'
        ]
        
        query_lower = query.lower()
        return any(indicator in query_lower for indicator in followup_indicators)
    
    def _is_demo_summary_request(self, query: str, history: List[Dict[str, Any]]) -> bool:
        """Detect if user is asking for a summary of a previously referenced demo"""
        if not history:
            return False
        
        query_lower = query.lower()
        demo_summary_patterns = [
            'what is that demo about',
            'what does that demo do',
            'tell me about that demo',
            'what is that architecture about',
            'what does that architecture do',
            'learn more about that demo',
            'learn more about that architecture',
            'want to learn more about that demo',
            'want to learn more about that architecture',
            'tell me more about that demo',
            'tell me more about that architecture',
            # Add colloquial variations
            'whats that demo about',
            'whats that architecture about',
            'what\'s that demo about',
            'what\'s that architecture about',
            'whats that about',
            'what\'s that about',
            'that demo about',
            'that architecture about',
            'about that demo',
            'about that architecture'
        ]
        
        return any(pattern in query_lower for pattern in demo_summary_patterns)
    
    def _handle_demo_summary_request(self, query: str, history: List[Dict[str, Any]]) -> str:
        """Handle requests for demo summaries from previous responses"""
        if not history:
            return "I don't see any previous demo references to summarize."
        
        # Get the last response to extract the referenced demo
        last_response = history[-1]['response']
        
        # Extract the referenced demo/architecture from the previous response
        import re
        
        # First try the old "File:" pattern
        file_match = re.search(r'File: ([^\n]+)', last_response)
        referenced_item = None
        
        if file_match:
            referenced_item = file_match.group(1).strip()
        else:
            # Look for conversational patterns like "check out this architecture: Name (architecture)"
            architecture_patterns = [
                # Handle bold markdown format: **Name** (type)
                r'check out this architecture: \*\*([^*]+)\*\* \(architecture\)',
                r'check out this demo: \*\*([^*]+)\*\* \(demo\)',
                r'check out this architecture: \[?\*\*([^*]+)\*\*\]?\([^)]+\) \(architecture\)',
                r'check out this demo: \[?\*\*([^*]+)\*\*\]?\([^)]+\) \(demo\)',
                
                # Handle link format: [**Name**](URL) (type)
                r'check out this architecture: \[\*\*([^*]+)\*\*\]\([^)]+\) \(architecture\)',
                r'check out this demo: \[\*\*([^*]+)\*\*\]\([^)]+\) \(demo\)',
                
                # Original patterns for backward compatibility
                r'check out this architecture: ([^(]+) \(architecture\)',
                r'check out this demo: ([^(]+) \(demo\)',
                r'\[?\*?\*?([^*\]]+)\*?\*?\]?\([^)]+\) \(architecture\)',
                r'\[?\*?\*?([^*\]]+)\*?\*?\]?\([^)]+\) \(demo\)',
                r'architecture: ([^(]+) \(architecture\)',
                r'demo: ([^(]+) \(demo\)',
                
                # Handle "If you want to learn more" pattern specifically
                r'If you want to learn more, check out this architecture: \*\*([^*]+)\*\* \(architecture\)',
                r'If you want to learn more, check out this demo: \*\*([^*]+)\*\* \(demo\)',
                r'If you want to learn more, check out this architecture: \[\*\*([^*]+)\*\*\]\([^)]+\) \(architecture\)',
                r'If you want to learn more, check out this demo: \[\*\*([^*]+)\*\*\]\([^)]+\) \(demo\)'
            ]
            
            for pattern in architecture_patterns:
                match = re.search(pattern, last_response, re.IGNORECASE)
                if match:
                    referenced_item = match.group(1).strip()
                    break
        
        if not referenced_item:
            return "I couldn't find a specific demo or architecture reference in our previous conversation."
        
        # Search for documents with this filename
        all_docs = self.retriever.retrieve(referenced_item, top_k=20)  # Search by the referenced name
        
        target_doc = None
        for doc in all_docs:
            doc_filename = doc.metadata.get('filename', '')
            doc_title = doc.metadata.get('title', '')
            
            # Try exact matches first
            if (doc_filename == referenced_item or 
                doc_title == referenced_item):
                target_doc = doc
                break
            # Try partial matches
            elif (referenced_item.lower() in doc_filename.lower() or 
                  doc_filename.lower() in referenced_item.lower() or
                  referenced_item.lower() in doc_title.lower() or
                  doc_title.lower() in referenced_item.lower()):
                target_doc = doc
                break
        
        if not target_doc:
            # Try searching by the filename directly
            filename_docs = self.retriever.retrieve(referenced_item, top_k=5)
            if filename_docs:
                target_doc = filename_docs[0]
            else:
                return f"I couldn't find details about the {referenced_item} demo in the database."
        
        # Generate a short summary of just this demo
        query_lower = query.lower()
        is_learn_more_request = any(pattern in query_lower for pattern in [
            'learn more about', 'want to learn more', 'tell me more'
        ])
        
        # Get demo/architecture type
        asset_type = target_doc.metadata.get('asset_type', 'demo')
        demo_or_arch = 'architecture' if 'architecture' in asset_type.lower() else 'demo'
        
        # Get title and URL
        title = target_doc.metadata.get('title', 'Unknown')
        url = target_doc.metadata.get('url', '')
        
        summary_prompt = f"""Provide a brief 1-2 sentence summary of what this {demo_or_arch} is about:

Title: {title}
Content: {target_doc.page_content[:500]}...

Summary should focus on what the {demo_or_arch} demonstrates or shows, nothing else."""
        
        summary = self.llm_client.generate_response(summary_prompt, max_tokens=150)
        
        if not summary:
            summary = f"This {demo_or_arch} shows architecture and implementation patterns related to {title}."
        
        # Format response based on request type
        if is_learn_more_request:
            if url:
                return f"Of course! That [**{title}**]({url}) {demo_or_arch} is about {summary.lower()}"
            else:
                return f"Of course! That **{title}** {demo_or_arch} is about {summary.lower()}"
        else:
            if url:
                return f"The [**{title}**]({url}) {demo_or_arch} {summary.lower()}"
            else:
                return f"The **{title}** {demo_or_arch} {summary.lower()}"
    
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
    
    def _rank_by_question_type_with_personalization(self, docs: List[Document], 
                                                   profiles: List[DocumentProfile], 
                                                   analysis, template: Dict, 
                                                   history: List[Dict[str, Any]]) -> List[tuple[Document, DocumentProfile]]:
        """Rank documents by question type with personalization based on user interests"""
        
        # Get user interests from history
        user_interests = self.user_profiler.analyze_user_interests(history)
        user_focus = self.user_profiler.get_user_technical_focus(history)
        
        # Print user interests for debugging
        if user_interests:
            print(f"👤 User interests detected: {list(user_interests.keys())}")
        if user_focus:
            print(f"🎯 User technical focus: {user_focus}")
        
        # Create document-profile pairs with scores
        doc_profile_pairs = []
        
        for doc, profile in zip(docs, profiles):
            # Base score from original ranking logic
            base_score = self._calculate_base_score(doc, profile, analysis, template)
            
            # Personalization score based on user interests
            personalization_score = self.user_profiler.score_document_for_user(doc, user_interests)
            
            # Combine scores: 60% base relevance + 40% personalization
            if user_interests:
                combined_score = (0.6 * base_score) + (0.4 * personalization_score)
            else:
                combined_score = base_score
            
            doc_profile_pairs.append((doc, profile, combined_score))
        
        # Sort by combined score (highest first)
        doc_profile_pairs.sort(key=lambda x: x[2], reverse=True)
        
        # Return without the score for compatibility
        return [(doc, profile) for doc, profile, _ in doc_profile_pairs]
    
    def _calculate_base_score(self, doc: Document, profile: DocumentProfile, 
                            analysis, template: Dict) -> float:
        """Calculate base relevance score for a document"""
        # This is a simplified scoring - in practice, you'd use the original ranking logic
        
        # Score based on document type preferences
        preferred_types = template.get('preferred_doc_types', [])
        # Use a simple type score since we don't have direct access to document_type
        type_score = 0.7  # Default score
        
        # Score based on similarity (if available)
        similarity_score = doc.metadata.get('similarity_score', 0.5)
        
        # Combine scores
        return (type_score * 0.3) + (similarity_score * 0.7)

    def _generate_conversational_response(self, query: str, analysis, sourceable_docs, 
                                        reference_only_docs, conversation_context: str, 
                                        is_followup: bool, history: List[Dict[str, Any]]) -> str:
        """Generate response with conversation awareness and personalization"""
        
        # Analyze documents
        sourceable_profiles = [self.query_analyzer.doc_analyzer.analyze_document(doc) for doc in sourceable_docs]
        reference_profiles = [self.query_analyzer.doc_analyzer.analyze_document(doc) for doc in reference_only_docs]
        
        # Get response template
        question_type = analysis.question_type
        template = RESPONSE_TEMPLATES.get(question_type, RESPONSE_TEMPLATES[QuestionType.DEMO_REQUEST])
        
        # Rank documents with personalization and limit to maximum 3
        ranked_docs_profiles = self._rank_by_question_type_with_personalization(
            sourceable_docs, sourceable_profiles, analysis, template, history
        )
        
        # Limit to maximum 3 documents
        ranked_docs_profiles = ranked_docs_profiles[:3]
        
        # Create context
        context = self._create_enhanced_context(ranked_docs_profiles, analysis)
        if reference_only_docs:
            reference_context = self._create_reference_context(reference_only_docs, reference_profiles)
            context += "\n\n=== REFERENCE-ONLY DOCUMENTS ===\n" + reference_context
        
        # Build conversational prompt
        system_prompt = template['system_prompt']
        
        # Add conversation awareness
        if conversation_context:
            system_prompt += "\n\nYou are having a conversation with the user. Use the conversation context to provide relevant, contextual responses."
        
        if is_followup:
            system_prompt += "\n\nThis appears to be a follow-up question. Reference previous context when appropriate and provide a natural conversational response."
        
        # Generate response based on question type
        if question_type == QuestionType.WHAT_IS_EXPLANATION:
            response = self._generate_conversational_what_is_response(
                query, analysis, context, conversation_context, is_followup
            )
        elif question_type == QuestionType.DEMO_DESCRIPTION:
            response = self._generate_conversational_demo_description_response(
                query, analysis, context, conversation_context, is_followup
            )
        elif question_type == QuestionType.COMPARISON:
            response = self._generate_conversational_comparison_response(
                query, analysis, context, conversation_context, is_followup, ranked_docs_profiles
            )
        else:
            response = self._generate_conversational_standard_response(
                query, analysis, context, conversation_context, is_followup, template, ranked_docs_profiles
            )
        
        return response
    
    def _generate_conversational_what_is_response(self, query: str, analysis, context: str, 
                                                conversation_context: str, is_followup: bool) -> str:
        """Generate conversational 'what is' response"""
        
        conversation_prefix = ""
        if is_followup and conversation_context:
            conversation_prefix = "Building on our previous discussion, "
        
        full_prompt = f"""You are a technical educator having a conversation with a user. 
        Provide a natural, conversational response.

{conversation_prefix}

Previous Conversation Context:
{conversation_context}

Enhanced Document Context:
{context}

Current Query: {query}

You MUST respond in this EXACT format for "what is" questions:

{conversation_prefix}[Provide a brief, clear definition of the concept in 1-2 sentences that directly answers "what is X"]

If you want to learn more, check out this architecture: **[Source Name]** ([Asset Type])
*File: [Filename]*

Requirements:
- Be conversational and reference previous context when appropriate
- Keep the definition brief and focused (1-2 sentences maximum)
- Choose only ONE most relevant architecture resource for further learning
- Use the TITLE field from document context for [Source Name]
- Use the ASSET_TYPE field for [Asset Type]  
- Use the Filename field for [Filename]
- No additional description of the architecture - just point to it for further learning
"""
        
        response = self.llm_client.generate_response(full_prompt, max_tokens=2000)
        return response if response else "Error generating conversational response"
    
    def _generate_conversational_demo_description_response(self, query: str, analysis, context: str, 
                                                         conversation_context: str, is_followup: bool) -> str:
        """Generate conversational demo description response"""
        
        conversation_prefix = ""
        if is_followup and conversation_context:
            conversation_prefix = "Building on our previous discussion, "
        
        full_prompt = f"""You are a demo description specialist having a conversation with a user. 
        Provide a natural, conversational response that explains what a specific demo is about.

{conversation_prefix}

Previous Conversation Context:
{conversation_context}

Enhanced Document Context:
{context}

Current Query: {query}

You MUST respond in this EXACT format for demo description questions:

{conversation_prefix}The [**[Source Name]**]([URL]) demo [provide 1-2 brief sentences describing what this demo demonstrates and its key value. Keep it concise and focused.]

Note: If no URL is available for a document (URL field is empty), use this format instead:
{conversation_prefix}The **[Source Name]** demo [provide 1-2 brief sentences describing what this demo demonstrates and its key value.]

Requirements:
- Be conversational and reference previous context when appropriate
- Start with "The [Demo Name] demo" where Demo Name is linked to its URL
- Use the TITLE field from document context for [Source Name] 
- Use the exact URL field from document context for [URL] - do not modify it
- Follow with 1-2 brief, concise sentences maximum
- Focus on what the demo shows and its main benefit/learning objective
- Be specific but concise - avoid lengthy explanations
- Choose the most relevant demo document from the context
"""
        
        response = self.llm_client.generate_response(full_prompt, max_tokens=500)
        return response if response else "Error generating demo description response"
    
    def _generate_conversational_comparison_response(self, query: str, analysis, context: str,
                                                   conversation_context: str, is_followup: bool, ranked_docs_profiles) -> str:
        """Generate conversational comparison response"""
        
        conversation_prefix = ""
        if is_followup and conversation_context:
            conversation_prefix = "Building on our previous discussion, "
        
        # Extract comparison entities from query
        comparison_terms = []
        query_lower = query.lower()
        
        # Common comparison patterns
        if ' vs ' in query_lower or ' versus ' in query_lower:
            parts = query_lower.replace(' versus ', ' vs ').split(' vs ')
            if len(parts) == 2:
                comparison_terms = [parts[0].strip(), parts[1].strip()]
        elif ' and ' in query_lower and ('compare' in query_lower or 'difference' in query_lower):
            # Handle "compare X and Y" format
            import re
            match = re.search(r'compare\s+(.+?)\s+and\s+(.+?)(?:\s|$)', query_lower)
            if match:
                comparison_terms = [match.group(1).strip(), match.group(2).strip()]
        
                 # Build comparison prompt
        full_prompt = f"""You are a technology analyst having a conversation with a user. 
Provide a concise, focused comparison.

{conversation_prefix}

Previous Conversation Context:
{conversation_context}

Enhanced Document Context:
{context}

Current Query: {query}

You MUST respond in this EXACT format for comparison questions:

{conversation_prefix}Here's a quick comparison:

**When to Choose Each:**
• Choose [Option 1] when: [business/technical reason - cost, features, integrations]
• Choose [Option 2] when: [business/technical reason - cost, features, integrations]

**Related Assets:**
1. **[Source Name]** ([Asset Type]) - [3-4 word explanation]
   *File: [Filename]*
2. **[Source Name]** ([Asset Type]) - [3-4 word explanation] [Only if 2+ documents available]
   *File: [Filename]*

Requirements:
- Be conversational and reference previous context when appropriate
- Focus on BUSINESS/TECHNICAL reasons (cost, performance, features, integrations, compliance)
- NEVER use circular logic like "choose AWS when you need AWS"
- Give actual decision criteria like "lower costs", "better enterprise integrations", "stronger compliance", etc.
- Use the TITLE field from document context for [Source Name]
- Use the ASSET_TYPE field for [Asset Type]
- Use the Filename field for [Filename]
- Asset explanations must be 3-4 words maximum
- Maximum 2 related assets to keep focused
- Be concise and actionable
"""
        
        response = self.llm_client.generate_response(full_prompt, max_tokens=1500)
        return response if response else "Error generating comparison response"
    
    def _check_specificity_mismatch(self, query: str, ranked_docs_profiles) -> dict:
        """Check if user query is very specific but documents are only generic"""
        
        # Extract specific terms that users often ask about
        specific_providers = ['oracle cloud', 'oracle', 'google cloud', 'gcp', 'alibaba cloud', 'digital ocean', 'linode', 'vmware']
        specific_companies = ['oracle', 'sap', 'salesforce', 'workday', 'servicenow', 'snowflake', 'databricks']
        specific_technologies = ['kubernetes', 'docker', 'terraform', 'helm', 'istio', 'prometheus', 'grafana']
        
        query_lower = query.lower()
        
        # Check what specific terms are mentioned in query (prioritize longer terms)
        found_terms = []
        all_terms = specific_providers + specific_companies + specific_technologies
        # Sort by length (descending) to prioritize longer, more specific terms
        all_terms.sort(key=len, reverse=True)
        
        for term in all_terms:
            if term in query_lower:
                # Check if this term is not already covered by a longer term
                if not any(term in longer_term for longer_term in found_terms):
                    found_terms.append(term)
        
        if not found_terms:
            return {"has_mismatch": False}
        
        # Check if documents actually contain these specific terms
        docs_contain_terms = []
        for doc, profile in ranked_docs_profiles:
            doc_content = doc.page_content.lower()
            doc_title = doc.metadata.get('title', '').lower()
            doc_summary = doc.metadata.get('summary', '').lower()
            full_doc_text = f"{doc_content} {doc_title} {doc_summary}"
            
            for term in found_terms:
                if term in full_doc_text:
                    docs_contain_terms.append(term)
                    break
        
        # If user asked for specific terms but none of the docs contain them, it's a mismatch
        missing_terms = [term for term in found_terms if term not in docs_contain_terms]
        # Remove duplicates and sub-terms
        unique_missing_terms = []
        for term in missing_terms:
            if not any(term in longer_term for longer_term in unique_missing_terms):
                unique_missing_terms.append(term)
        
        return {
            "has_mismatch": len(unique_missing_terms) > 0,
            "requested_terms": found_terms,
            "missing_terms": unique_missing_terms,
            "found_terms": docs_contain_terms
        }
    
    def _generate_conversational_standard_response(self, query: str, analysis, context: str,
                                                 conversation_context: str, is_followup: bool, template: Dict, ranked_docs_profiles) -> str:
        """Generate conversational response for non-'what is' questions"""
        
        conversation_prefix = ""
        if is_followup and conversation_context:
            conversation_prefix = "Continuing our discussion, "
        
        # Check for specificity mismatch
        specificity_mismatch = self._check_specificity_mismatch(query, ranked_docs_profiles)
        
        # Get document count from actual ranked documents (not context parsing)
        doc_count = len(ranked_docs_profiles)
        
        # Extract asset types from the actual documents
        asset_types = []
        for doc, profile in ranked_docs_profiles:
            asset_type = doc.metadata.get('asset_type', 'unknown')
            if asset_type and asset_type != 'unknown':
                asset_types.append(asset_type)
        
        # Create intelligent intro based on asset types
        if asset_types:
            from collections import Counter
            type_counts = Counter(asset_types)
            
            # Handle mixed or single type results intelligently
            if doc_count == 1:
                # Single document - use its specific type
                asset_type = asset_types[0]
                if 'demo' in asset_type.lower():
                    intro_text = f"This is 1 demo you should check out!"
                elif 'architecture' in asset_type.lower():
                    intro_text = f"This is 1 architecture you should check out!"
                else:
                    intro_text = f"Here is 1 {asset_type} you should check out!"
            else:
                # Multiple documents - check if all same type or mixed
                unique_types = list(type_counts.keys())
                if len(unique_types) == 1:
                    # All same type
                    asset_type = unique_types[0]
                    if 'demo' in asset_type.lower():
                        intro_text = f"These are {doc_count} demos you should check out!"
                    elif 'architecture' in asset_type.lower():
                        intro_text = f"These are {doc_count} architectures you should check out!"
                    else:
                        intro_text = f"These are {doc_count} {asset_type}s you should check out!"
                else:
                    # Mixed types - describe what we have
                    demo_count = sum(1 for t in asset_types if 'demo' in t.lower())
                    arch_count = sum(1 for t in asset_types if 'architecture' in t.lower())
                    
                    if demo_count > 0 and arch_count > 0:
                        if demo_count == 1 and arch_count == 1:
                            intro_text = f"Here are 1 demo and 1 architecture you should check out!"
                        else:
                            intro_text = f"Here are {demo_count} demos and {arch_count} architectures you should check out!"
                    else:
                        # Fall back to most common type
                        most_common_type = type_counts.most_common(1)[0][0]
                        if 'demo' in most_common_type.lower():
                            intro_text = f"These are {doc_count} demos you should check out!"
                        elif 'architecture' in most_common_type.lower():
                            intro_text = f"These are {doc_count} architectures you should check out!"
                        else:
                            intro_text = f"These are {doc_count} assets you should check out!"
        else:
            intro_text = f"Here are {doc_count} assets you should check out!"
        
        # Handle specificity mismatch
        if specificity_mismatch["has_mismatch"]:
            missing_terms_str = ", ".join(specificity_mismatch["missing_terms"])
            # For specificity mismatches, limit to 2 assets to stay focused
            mismatch_count = min(doc_count, 2)
            if mismatch_count == 1:
                honest_intro = f"I don't have assets specifically for **{missing_terms_str}**, but here is 1 related asset that might help:"
            else:
                honest_intro = f"I don't have assets specifically for **{missing_terms_str}**, but here are {mismatch_count} related assets that might help:"
            
            full_prompt = f"""{template['system_prompt']}

You are having a conversation with a user. Be honest about limitations while still being helpful.

Previous Conversation Context:
{conversation_context}

Enhanced Document Context:
{context}

Current Query: {query}

The user asked specifically about: {missing_terms_str}
But the available documents don't contain specific content about those terms.

You MUST respond in this EXACT format:

{conversation_prefix}{honest_intro}

1. **[Source Name]** ([Asset Type]) - [How this might be relevant as general context]
   *File: [Filename]*
2. **[Source Name]** ([Asset Type]) - [How this might be relevant as general context] [Only if 2+ documents available]
   *File: [Filename]*

Requirements:
- Be honest that these aren't specifically about {missing_terms_str}
- Explain how each asset might still be helpful as related/general content
- Use the TITLE field from document context for [Source Name]
- Use the ASSET_TYPE field for [Asset Type]
- Use the Filename field for [Filename]
- MAXIMUM 2 sources for specificity mismatches to stay focused
"""
        else:
            full_prompt = f"""{template['system_prompt']}

You are having a conversation with a user. Be natural and conversational.

Previous Conversation Context:
{conversation_context}

Enhanced Document Context:
{context}

Current Query: {query}

You MUST respond in this EXACT format:

{intro_text}

1. **[Source Name]** ([Asset Type]) - [Brief relevance explanation]
   *File: [Filename]*
2. **[Source Name]** ([Asset Type]) - [Brief relevance explanation] [Only if 2+ documents available]
   *File: [Filename]*
3. **[Source Name]** ([Asset Type]) - [Brief relevance explanation] [Only if 3 documents available]
   *File: [Filename]*

Requirements:
- Be conversational and reference previous context when appropriate
- Use the TITLE field from document context for [Source Name]
- Use the ASSET_TYPE field for [Asset Type]
- Use the Filename field for [Filename]
- Use the exact intro text provided above: "{intro_text}"
- MAXIMUM 3 sources - never show more than 3 documents
"""
        
        response = self.llm_client.generate_response(full_prompt, max_tokens=2500)
        return response if response else "Error generating conversational standard response"
    
    def _generate_no_results_response_with_memory(self, analysis, conversation_context: str) -> str:
        """Generate no results response with conversation memory"""
        
        context_reference = ""
        if conversation_context:
            context_reference = "Based on our conversation, it seems like you're looking for something specific. "
        
        return f"""{context_reference}I couldn't find relevant architecture assets for your {analysis.question_type.value} query.

💡 **Suggestions:**
- Try rephrasing your question
- Use more specific or broader terms
- Ask about related technologies

Would you like to try a different approach or ask about something else?"""
    
    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """Get session information"""
        if session_id not in self.session_data:
            return {'session_id': session_id, 'query_count': 0, 'history': []}
        
        return {
            'session_id': session_id,
            'query_count': self.session_data[session_id]['query_count'],
            'history': self.session_data[session_id]['history'][-5:]  # Last 5 queries
        }

    def get_retrieval_stats(self) -> Dict[str, Any]:
        """Get retrieval system statistics"""
        return self.retriever.get_retrieval_stats()

    def get_metadata_options(self) -> Dict[str, Any]:
        """Get available metadata filtering options for the UI"""
        return self.retriever.get_metadata_summary()

    def search_by_metadata(self, criteria: Dict[str, str], limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search assets by metadata criteria for API usage.
        
        Args:
            criteria: Dictionary of metadata criteria 
            limit: Maximum number of results
            
        Returns:
            List of asset information dictionaries
        """
        try:
            docs = self.retriever.get_assets_by_criteria(criteria, limit)
            
            assets = []
            for doc in docs:
                asset = {
                    'title': doc.metadata.get('title', doc.metadata.get('filename', 'Unknown')),
                    'filename': doc.metadata.get('filename', 'unknown'),
                    'asset_type': doc.metadata.get('asset_type', 'unknown'),
                    'product_type': doc.metadata.get('product_type', ''),
                    'platform': doc.metadata.get('platform', ''),
                    'solution': doc.metadata.get('solution', ''),
                    'vertical': doc.metadata.get('vertical', ''),
                    'summary': doc.metadata.get('summary', ''),
                    'url': doc.metadata.get('url', '')
                }
                assets.append(asset)
            
            return assets
            
        except Exception as e:
            print(f"Error in metadata search: {e}")
            return []

# ============================================================================
# FLASK WEB APP
# ============================================================================

def create_flask_app(chatbot: ArchBotWeb) -> Flask:
    """Create Flask application"""
    app = Flask(__name__)
    CORS(app)
    
    @app.route('/')
    def index():
        return render_template_string(WEB_TEMPLATE)
    
    @app.route('/api/chat', methods=['POST'])
    def chat():
        try:
            data = request.json
            if not data:
                return jsonify({'success': False, 'error': 'No JSON data provided'}), 400
                
            query = data.get('query', '')
            session_id = data.get('session_id', request.remote_addr)
            
            if not query:
                return jsonify({'success': False, 'error': 'No query provided'}), 400
            
            result = chatbot.web_search_and_respond(query, session_id)
            return jsonify(result)
        
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/session/<session_id>')
    def get_session(session_id):
        try:
            session_info = chatbot.get_session_info(session_id)
            return jsonify(session_info)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/health')
    def health():
        return jsonify({'status': 'healthy', 'service': 'Enhanced ArchBotTwo Web'})
    
    @app.route('/api/interests/<session_id>')
    def get_user_interests(session_id):
        try:
            session_info = chatbot.get_session_info(session_id)
            if 'history' in session_info:
                user_interests = chatbot.user_profiler.analyze_user_interests(session_info['history'])
                user_focus = chatbot.user_profiler.get_user_technical_focus(session_info['history'])
                return jsonify({
                    'interests': user_interests,
                    'focus_areas': user_focus,
                    'query_count': session_info['query_count']
                })
            else:
                return jsonify({'interests': {}, 'focus_areas': [], 'query_count': 0})
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/suggestions/<session_id>')
    def get_personalized_suggestions(session_id):
        try:
            session_info = chatbot.get_session_info(session_id)
            history = session_info.get('history', [])
            
            # Create validation callback to test suggestions
            def validate_suggestion(query: str):
                try:
                    # Test if query returns any results (quick check with 3 docs max)
                    retrieved_docs = chatbot.retriever.retrieve(query, top_k=3)
                    return retrieved_docs
                except Exception as e:
                    print(f"Validation error: {str(e)}")
                    return []
            
            suggestions = chatbot.user_profiler.generate_personalized_suggestions(
                history, validation_callback=validate_suggestion
            )
            return jsonify({'suggestions': suggestions})
        except Exception as e:
            return jsonify({'error': str(e), 'suggestions': []}), 500
    
    return app

# ============================================================================
# WEB TEMPLATE
# ============================================================================

WEB_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>ArchBot</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Red+Hat+Text:wght@300;400;500;600;700&display=swap');
        
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        .red-hat-text-regular {
            font-family: "Red Hat Text", sans-serif;
            font-optical-sizing: auto;
            font-weight: 400;
            font-style: normal;
        }
        
        .red-hat-text-medium {
            font-family: "Red Hat Text", sans-serif;
            font-optical-sizing: auto;
            font-weight: 500;
            font-style: normal;
        }
        
        .red-hat-text-semibold {
            font-family: "Red Hat Text", sans-serif;
            font-optical-sizing: auto;
            font-weight: 600;
            font-style: normal;
        }
        
        .red-hat-text-bold {
            font-family: "Red Hat Text", sans-serif;
            font-optical-sizing: auto;
            font-weight: 700;
            font-style: normal;
        }
        
        body { 
            font-family: "Red Hat Text", -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            font-optical-sizing: auto;
            font-weight: 400;
            font-style: normal;
            background: #e0e0e0;
            min-height: 100vh;
            padding: 20px;
        }
        .container { 
            max-width: 1000px; 
            margin: 0 auto; 
            background: white; 
            border-radius: 15px; 
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            overflow: hidden;
        }
        .header { 
            background: white;
            color: black; 
            padding: 30px; 
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .header-logo {
            flex: 0 0 auto;
            margin-right: 30px;
        }
        .header-logo img {
            height: 50px;
            width: auto;
            border-radius: 8px;
        }
        .header-text {
            flex: 1;
            text-align: right;
        }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .header p { font-size: 1.2em; opacity: 0.9; }
        .chat-area { 
            display: flex; 
            height: 600px; 
        }
        .chat-main { 
            flex: 1; 
            display: flex; 
            flex-direction: column; 
        }
        .chat-sidebar { 
            width: 300px; 
            background: #f8f9fa; 
            border-left: 1px solid #e9ecef; 
            padding: 20px; 
        }
        .messages { 
            flex: 1; 
            overflow-y: auto; 
            padding: 20px; 
            background: #fafafa;
        }
        .message { 
            margin: 15px 0; 
            padding: 15px; 
            border-radius: 10px; 
            max-width: 80%; 
            animation: fadeIn 0.3s ease-in;
        }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        .user-message { 
            background: #f56e6e; 
            color: white; 
            margin-left: auto; 
            text-align: right; 
        }
        .bot-message { 
            background: white; 
            border: 1px solid #e9ecef;
            padding: 12px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .input-area { 
            padding: 20px; 
            background: white; 
            border-top: 1px solid #e9ecef; 
        }
        .input-group { 
            display: flex; 
            gap: 10px; 
        }
        .input-field { 
            flex: 1; 
            padding: 15px; 
            border: 1px solid #ddd; 
            border-radius: 25px; 
            font-size: 16px;
            outline: none;
            transition: border-color 0.3s;
        }
        .input-field:focus { border-color: #667eea; }
        .send-btn { 
            background: #ee0000; 
            color: white; 
            border: none; 
            padding: 15px 30px; 
            border-radius: 25px; 
            cursor: pointer; 
            font-size: 16px;
            transition: transform 0.3s;
        }
        .send-btn:hover { transform: translateY(-2px); }
        .send-btn:disabled { opacity: 0.6; cursor: not-allowed; }
        .sidebar-section { 
            margin-bottom: 25px; 
            padding: 20px; 
            background: white; 
            border-radius: 10px; 
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .sidebar-section h3 { 
            color: #333; 
            margin-bottom: 15px; 
            font-size: 1.1em;
        }
        .stats { 
            display: flex; 
            justify-content: space-between; 
            align-items: center; 
            padding: 10px 0;
            border-bottom: 1px solid #f0f0f0;
        }
        .stats:last-child { border-bottom: none; }
        .stat-label { color: #666; font-size: 0.9em; }
        .stat-value { color: #333; font-weight: bold; }
        .typing { 
            padding: 15px; 
            background: white; 
            border-radius: 10px; 
            margin: 15px 0;
            border: 1px solid #e9ecef;
            display: none;
        }
        .typing-indicator { 
            display: inline-block; 
            width: 8px; 
            height: 8px; 
            border-radius: 50%; 
            background: #fce3e3; 
            margin: 0 2px;
            animation: typing 1.4s infinite both;
        }
        .typing-indicator:nth-child(1) { animation-delay: -0.32s; }
        .typing-indicator:nth-child(2) { animation-delay: -0.16s; }
        @keyframes typing { 0%, 80%, 100% { transform: scale(0); } 40% { transform: scale(1); } }
        .suggestions { 
            display: flex; 
            flex-wrap: wrap; 
            gap: 10px; 
            margin-top: 15px;
        }
        .suggestion { 
            background: #f8f9fa; 
            border: 1px solid #dee2e6; 
            padding: 8px 12px; 
            border-radius: 15px; 
            cursor: pointer; 
            font-size: 0.9em;
            transition: all 0.3s;
        }
        .suggestion:hover { 
            background: #667eea; 
            color: white; 
        }
        .loading { opacity: 0.7; }
        @media (max-width: 768px) {
            .chat-area { flex-direction: column; height: auto; }
            .chat-sidebar { width: 100%; order: -1; }
            .container { margin: 10px; }
            .header { padding: 20px; }
            .header h1 { font-size: 2em; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="header-logo">
                <img src="https://www.redhat.com/architect/portfolio/images/site-logo.png" alt="ArchBot Logo" />
            </div>
            <div class="header-text">
                <h1>ArchBot</h1>
                <p>Advanced Architecture Asset Intelligence</p>
            </div>
        </div>
        
        <div class="chat-area">
            <div class="chat-main">
                <div id="messages" class="messages">
                    <div class="bot-message">
                        <strong>Welcome to ArchBot!</strong><br><br>
                        I can help you find architecture patterns, demos, and best practices from our asset repository.<br><br>
                        <strong>Try asking about:</strong>
                        <ul style="margin: 10px 0; padding-left: 20px;">
                            <li>Specific technologies (e.g., "kubernetes architectures")</li>
                            <li>Implementation guides (e.g., "how to implement microservices")</li>
                            <li>Demo requests (e.g., "show me a cloud migration demo")</li>
                            <li>Best practices (e.g., "container security best practices")</li>
                        </ul>
                    </div>
                </div>
                
                <div id="typing" class="typing">
                    <span class="typing-indicator"></span>
                    <span class="typing-indicator"></span>
                    <span class="typing-indicator"></span>
                    ArchBotTwo is thinking...
                </div>
                
                <div class="input-area">
                    <div class="input-group">
                        <input type="text" id="messageInput" class="input-field" 
                               placeholder="Ask about architecture patterns, demos, or best practices..." 
                               autocomplete="off">
                        <button id="sendBtn" class="send-btn">Send</button>
                    </div>
                    
                    <div id="suggestions" class="suggestions">
                        <!-- Dynamic suggestions will be loaded here -->
                    </div>
                </div>
            </div>
            
            <div class="chat-sidebar">
                <div class="sidebar-section">
                    <h3>📊 Session Stats</h3>
                    <div class="stats">
                        <span class="stat-label">Queries</span>
                        <span class="stat-value" id="queryCount">0</span>
                    </div>
                    <div class="stats">
                        <span class="stat-label">Session</span>
                        <span class="stat-value" id="sessionId">...</span>
                    </div>
                </div>
                
                <div class="sidebar-section">
                    <h3>🎯 Your Interests</h3>
                    <div id="userInterests" style="font-size: 0.9em; color: #666; line-height: 1.5;">
                        Building your profile...
                    </div>
                </div>
                
                <div class="sidebar-section">
                    <h3>💡 Quick Tips</h3>
                    <div style="font-size: 0.9em; color: #666; line-height: 1.5;">
                        • Be specific in your queries<br>
                        • Try different question types<br>
                        • Ask for demos or examples<br>
                        • Request implementation guides
                    </div>
                </div>
                
                <div class="sidebar-section">
                    <h3>🚀 Features</h3>
                    <div style="font-size: 0.9em; color: #666; line-height: 1.5;">
                        ✅ Advanced pattern recognition<br>
                        ✅ Question type detection<br>
                        ✅ Tailored responses<br>
                        ✅ Real-time search
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        const sessionId = Math.random().toString(36).substring(7);
        let queryCount = 0;
        
        document.getElementById('sessionId').textContent = sessionId.substring(0, 8);
        
        function addMessage(content, isUser = false) {
            const messagesDiv = document.getElementById('messages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
            
            if (isUser) {
                messageDiv.textContent = content;
            } else {
                // Parse markdown-like formatting
                content = content.replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>');
                content = content.replace(/\\*(.*?)\\*/g, '<em>$1</em>');
                content = content.replace(/\\n/g, '<br>');
                messageDiv.innerHTML = content;
            }
            
            messagesDiv.appendChild(messageDiv);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
        
        function showTyping() {
            document.getElementById('typing').style.display = 'block';
        }
        
        function hideTyping() {
            document.getElementById('typing').style.display = 'none';
        }
        
        async function sendMessage() {
            const input = document.getElementById('messageInput');
            const sendBtn = document.getElementById('sendBtn');
            const query = input.value.trim();
            
            if (!query) return;
            
            // Disable input
            input.disabled = true;
            sendBtn.disabled = true;
            sendBtn.textContent = 'Sending...';
            
            // Add user message
            addMessage(query, true);
            input.value = '';
            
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
                    addMessage(result.response);
                    queryCount = result.query_count;
                    document.getElementById('queryCount').textContent = queryCount;
                    
                    // Update user interests and suggestions after queries
                    if (queryCount >= 1) {
                        updateUserInterests();
                        updatePersonalizedSuggestions();
                    }
                } else {
                    addMessage(`❌ Error: ${result.error || 'Unknown error'}`);
                }
            } catch (error) {
                hideTyping();
                addMessage(`❌ Network error: ${error.message}`);
            }
            
            // Re-enable input
            input.disabled = false;
            sendBtn.disabled = false;
            sendBtn.textContent = 'Send';
            input.focus();
        }
        
        function sendSuggestion(text) {
            document.getElementById('messageInput').value = text;
            sendMessage();
        }
        
        async function updateUserInterests() {
            try {
                const response = await fetch(`/api/session/${sessionId}`);
                const sessionData = await response.json();
                
                if (sessionData.history && sessionData.history.length >= 2) {
                    // Extract technical topics from user queries
                    const interests = extractInterests(sessionData.history);
                    
                    const interestsDiv = document.getElementById('userInterests');
                    if (interests.length > 0) {
                        interestsDiv.innerHTML = `
                            <strong>🎯 Your focus areas:</strong><br>
                            ${interests.map(interest => `• ${interest}`).join('<br>')}
                            <br><br>
                            <small>Recommendations are now personalized!</small>
                        `;
                    } else {
                        interestsDiv.innerHTML = 'Ask more questions to personalize your experience!';
                    }
                }
            } catch (error) {
                console.error('Error updating user interests:', error);
            }
        }
        
        function extractInterests(history) {
            const keywords = {
                'Container Technologies': ['kubernetes', 'docker', 'podman', 'openshift', 'helm'],
                'Development Tools': ['ansible', 'terraform', 'jenkins', 'git', 'cicd', 'pipeline'],
                'Cloud Platforms': ['aws', 'azure', 'gcp', 'openstack', 'cloud'],
                'Databases': ['postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch'],
                'Monitoring': ['prometheus', 'grafana', 'monitoring', 'logging', 'observability'],
                'Security': ['security', 'authentication', 'authorization', 'ssl', 'tls'],
                'Networking': ['network', 'vpc', 'firewall', 'load balancer', 'proxy'],
                'Microservices': ['microservices', 'service mesh', 'istio', 'api gateway'],
                'Architecture': ['architecture', 'design pattern', 'best practices', 'blueprint']
            };
            
            const interests = {};
            
            history.forEach(exchange => {
                const query = exchange.query.toLowerCase();
                
                Object.entries(keywords).forEach(([category, keywordList]) => {
                    keywordList.forEach(keyword => {
                        if (query.includes(keyword)) {
                            interests[category] = (interests[category] || 0) + 1;
                        }
                    });
                });
            });
            
            // Return top 3 interests
            return Object.entries(interests)
                .sort(([,a], [,b]) => b - a)
                .slice(0, 3)
                .map(([category]) => category);
        }
        
        async function updatePersonalizedSuggestions() {
            try {
                const response = await fetch(`/api/suggestions/${sessionId}`);
                const data = await response.json();
                
                if (data.suggestions) {
                    const suggestionsDiv = document.getElementById('suggestions');
                    suggestionsDiv.innerHTML = '';
                    
                    data.suggestions.forEach(suggestion => {
                        const suggestionEl = document.createElement('div');
                        suggestionEl.className = 'suggestion';
                        suggestionEl.innerHTML = `${suggestion.icon} ${suggestion.text.replace(/^(I want a|Show me|How do I|Give me an|What are) /i, '')}`;
                        suggestionEl.onclick = () => sendSuggestion(suggestion.text);
                        suggestionsDiv.appendChild(suggestionEl);
                    });
                }
            } catch (error) {
                console.error('Error updating suggestions:', error);
                // Fallback to default suggestions
                loadDefaultSuggestions();
            }
        }
        
        function loadDefaultSuggestions() {
            const suggestionsDiv = document.getElementById('suggestions');
            const defaultSuggestions = [
                {text: 'I want a demo for kubernetes deployment', icon: '🎯'},
                {text: 'What are microservices best practices?', icon: '📋'},
                {text: 'How do I implement CI/CD pipeline?', icon: '🔄'},
                {text: 'Compare Docker vs Podman', icon: '⚖️'}
            ];
            
            suggestionsDiv.innerHTML = '';
            defaultSuggestions.forEach(suggestion => {
                const suggestionEl = document.createElement('div');
                suggestionEl.className = 'suggestion';
                suggestionEl.innerHTML = `${suggestion.icon} ${suggestion.text.replace(/^(I want a|Show me|How do I|Give me an|What are) /i, '')}`;
                suggestionEl.onclick = () => sendSuggestion(suggestion.text);
                suggestionsDiv.appendChild(suggestionEl);
            });
        }
        
        // Event listeners
        document.getElementById('sendBtn').addEventListener('click', sendMessage);
        document.getElementById('messageInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
        
        // Focus input on load and load initial suggestions
        document.getElementById('messageInput').focus();
        
        // Load initial suggestions
        loadDefaultSuggestions();
    </script>
</body>
</html>
'''

# ============================================================================
# CHAINLIT INTERFACE (if available)
# ============================================================================

chatbot_instance = None

if CHAINLIT_AVAILABLE:
    @cl.on_chat_start
    async def start():
        global chatbot_instance
        await cl.Message(
            content="""# 🚀 Enhanced ArchBotTwo - Web Interface!

Welcome to the advanced architecture asset search system! 

## ✨ What I can help you with:
- **Demo Requests**: "I want a demo for kubernetes deployment"
- **Implementation Guides**: "How do I implement microservices monitoring?"
- **Best Practices**: "What are container security best practices?"
- **Technology Comparisons**: "Compare Docker vs Podman"
- **Architecture Patterns**: "Show me event-driven architecture examples"

## 🎯 Advanced Features:
- Intelligent question type detection
- Tailored responses based on your needs
- Comprehensive architecture asset search
- Real-time pattern recognition

What would you like to explore today?
""",
            author="Enhanced ArchBotTwo"
        ).send()
    
    @cl.on_message
    async def main(message: cl.Message):
        global chatbot_instance
        if not chatbot_instance:
            await cl.Message(content="❌ Chatbot not initialized", author="System").send()
            return
        
        # Show processing steps
        async with cl.Step(name="🔍 Analyzing Query") as step:
            step.output = "Analyzing your query with advanced pattern recognition..."
        
        async with cl.Step(name="📚 Searching Assets") as step:
            step.output = "Searching through architecture asset repository..."
        
        async with cl.Step(name="🧠 Generating Response") as step:
            step.output = "Generating tailored response..."
        
        # Get response
        session_id = cl.user_session.get("id", "chainlit")
        result = chatbot_instance.web_search_and_respond(message.content, session_id)
        
        if result['success']:
            await cl.Message(
                content=result['response'],
                author="Enhanced ArchBotTwo"
            ).send()
            
            # Show stats
            await cl.Message(
                content=f"📊 **Query #{result['query_count']}** | Response time: {result['response_time']:.2f}s",
                author="System"
            ).send()
        else:
            await cl.Message(
                content=f"❌ Error: {result['error']}",
                author="System"
            ).send()

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def find_latest_vectordb(base_path: str) -> Optional[tuple]:
    """Find the most recent vector database"""
    if not os.path.exists(base_path):
        return None
    
    db_pattern = os.path.join(base_path, "arch_vectordb_*")
    db_dirs = [path for path in glob.glob(db_pattern) if os.path.isdir(path)]
    
    if not db_dirs:
        return None
    
    db_dirs.sort(key=os.path.getmtime, reverse=True)
    latest_db = db_dirs[0]
    
    db_name = os.path.basename(latest_db)
    timestamp = db_name.replace("arch_vectordb_", "")
    collection_name = f"architecture_assets_{timestamp}"
    
    return latest_db, collection_name

# ============================================================================
# MAIN FUNCTION
# ============================================================================

def main():
    """Main function"""
    global chatbot_instance
    
    parser = argparse.ArgumentParser(description='Simple Enhanced ArchBotTwo Web Interface')
    parser.add_argument('--interface', choices=['flask', 'chainlit', 'both'], 
                       default='flask', help='Web interface type')
    parser.add_argument('--database', type=str, default='./vectordb',
                       help='Path to vector database')
    parser.add_argument('--port', type=int, default=5000,
                       help='Port for Flask server')
    parser.add_argument('--host', type=str, default='localhost',
                       help='Host for Flask server')
    
    args = parser.parse_args()
    
    try:
        # Load settings
        settings = Settings()
        
        # Find database
        result = find_latest_vectordb(args.database)
        if not result:
            print(f"❌ No vector databases found in: {args.database}")
            print(f"💡 Create one first using: python Create_VectorDB.py")
            return
        
        db_path, collection_name = result
        print(f"🗄️  Using database: {os.path.basename(db_path)}")
        
        # Create chatbot
        chatbot = ArchBotWeb(db_path, collection_name, settings.gemini_api_key)
        chatbot_instance = chatbot
        
        # Launch interface
        if args.interface == 'flask':
            if not FLASK_AVAILABLE:
                print("❌ Flask not available")
                return
            
            print(f"🌐 Starting Flask server...")
            print(f"📍 URL: http://{args.host}:{args.port}")
            print(f"🚀 Ready to use!")
            
            app = create_flask_app(chatbot)
            app.run(host=args.host, port=args.port, debug=True)
            
        elif args.interface == 'chainlit':
            if not CHAINLIT_AVAILABLE:
                print("❌ Chainlit not available")
                return
            
            print("🎨 Chainlit mode - run with: chainlit run examples/archbotenhanced_web_simple.py")
            
        elif args.interface == 'both':
            print("🚀 Both interfaces mode")
            print(f"📍 Flask: http://{args.host}:{args.port}")
            print(f"📍 Chainlit: Run separately with 'chainlit run examples/archbotenhanced_web_simple.py'")
            
            app = create_flask_app(chatbot)
            app.run(host=args.host, port=args.port, debug=True)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 