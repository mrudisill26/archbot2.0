"""
Enhanced ArchBotTwo - Advanced Pattern Recognition & Response Differentiation

Key Enhancements:
1. Sophisticated document pattern recognition (technical depth, target audience, maturity)
2. Advanced question type detection with confidence scoring
3. Tailored response generation for different question types
4. Enhanced business context and technical entity extraction
5. Adaptive response styles based on user preferences

Usage:
    python arch_bottwo_enhanced.py [--database DB_PATH] [--collection COLLECTION_NAME]
"""

import os
import sys
import argparse
import glob
import re
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple, Set
from collections import Counter
from dataclasses import dataclass
from enum import Enum

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import Settings
from src.processing.embedder import Embedder
from src.vectorstore.chroma_store import ChromaStore
from src.vectorstore.retriever import Retriever
from src.llm.gemini_client import GeminiClient
from langchain_core.documents import Document

# ============================================================================
# ENHANCED CONFIGURATION & TYPES
# ============================================================================

DEFAULT_VECTORDB_PATH = './vectordb'

class QuestionType(Enum):
    """Enhanced question type classification"""
    DEMO_REQUEST = "demo_request"           # "I want a demo for X"
    DEMO_DESCRIPTION = "demo_description"   # "What is [specific demo] about? Tell me about [demo]"
    HOW_TO_GUIDE = "how_to_guide"          # "How do I implement X?"
    WHAT_IS_EXPLANATION = "what_is"        # "What is X? Explain Y"
    COMPARISON = "comparison"              # "Compare X vs Y"
    BEST_PRACTICES = "best_practices"      # "Best practices for X"
    TROUBLESHOOTING = "troubleshooting"    # "Fix/resolve/debug X"
    IMPLEMENTATION = "implementation"      # "Build/create/architect X"
    TECHNOLOGY_SELECTION = "tech_selection"# "Which technology for X?"
    USE_CASE_DISCOVERY = "use_case"       # "Use cases for X"
    ARCHITECTURE_REVIEW = "arch_review"   # "Review/evaluate X architecture"
    METADATA_FILTER = "metadata_filter"   # "Show me assets that are solution patterns" or "assets on cloud platforms"

class DocumentType(Enum):
    """Document characteristics for better matching"""
    HANDS_ON_DEMO = "hands_on_demo"
    CONCEPTUAL_GUIDE = "conceptual_guide"
    TECHNICAL_REFERENCE = "technical_reference"
    IMPLEMENTATION_GUIDE = "implementation_guide"
    BEST_PRACTICES = "best_practices"
    TROUBLESHOOTING = "troubleshooting"
    BUSINESS_CASE = "business_case"
    COMPARISON_ANALYSIS = "comparison"

@dataclass
class EnhancedQueryAnalysis:
    """Comprehensive query analysis with confidence scoring"""             
    original_query: str
    question_type: QuestionType
    confidence_score: float
    keywords: List[str]
    technical_entities: Dict[str, List[str]]
    business_context: Dict[str, Any]
    urgency_indicators: List[str]
    complexity_level: str
    response_style_preference: str
    target_audience: List[str]

@dataclass
class DocumentProfile:
    """Enhanced document analysis profile"""
    filename: str
    document_types: List[DocumentType]
    technical_depth: float       # 0-1 scale
    implementation_readiness: float  # 0-1 scale
    business_relevance: float    # 0-1 scale
    target_audiences: List[str]  # ['developers', 'architects', 'business']
    technologies: List[str]
    methodologies: List[str]
    industries: List[str]
    maturity_level: str         # 'prototype', 'pilot', 'production'
    key_topics: List[str]

# ============================================================================
# ENHANCED PATTERN RECOGNITION
# ============================================================================

# Sophisticated technology patterns with subcategories
ENHANCED_TECH_PATTERNS = {
    'cloud_platforms': {
        'aws': ['aws', 'amazon web services', 'ec2', 's3', 'lambda', 'cloudformation', 'eks'],
        'azure': ['azure', 'microsoft azure', 'arm templates', 'azure functions', 'aks'],
        'gcp': ['gcp', 'google cloud', 'compute engine', 'cloud functions', 'gke'],
        'multi_cloud': ['multi-cloud', 'hybrid cloud', 'cloud agnostic', 'cloud federation']
    },
    'container_ecosystem': {
        'kubernetes': ['kubernetes', 'k8s', 'kubectl', 'helm', 'pods', 'deployments', 'ingress'],
        'openshift': ['openshift', 'ocp', 'red hat openshift', 'source-to-image'],
        'docker': ['docker', 'containers', 'dockerfile', 'containerization', 'docker-compose'],
        'orchestration': ['container orchestration', 'service mesh', 'istio', 'linkerd']
    },
    'development_tools': {
        'cicd': ['ci/cd', 'jenkins', 'gitlab ci', 'github actions', 'tekton', 'pipeline'],
        'iac': ['terraform', 'ansible', 'infrastructure as code', 'cloudformation', 'pulumi'],
        'monitoring': ['prometheus', 'grafana', 'monitoring', 'observability', 'logging']
    },
    'data_technologies': {
        'databases': ['postgresql', 'mongodb', 'redis', 'elasticsearch', 'mysql'],
        'big_data': ['hadoop', 'spark', 'kafka', 'data lake', 'etl', 'data pipeline'],
        'analytics': ['analytics', 'bi', 'data warehouse', 'tableau', 'power bi']
    },
    'ai_ml_technologies': {
        'platforms': ['openshift ai', 'kubeflow', 'mlflow', 'sagemaker'],
        'frameworks': ['tensorflow', 'pytorch', 'scikit-learn', 'keras'],
        'mlops': ['mlops', 'model deployment', 'ml pipeline', 'model serving']
    }
}

# Business context patterns
BUSINESS_CONTEXT_PATTERNS = {
    'industries': {
        'financial': ['banking', 'finance', 'fintech', 'trading', 'insurance', 'payment'],
        'healthcare': ['healthcare', 'medical', 'patient', 'clinical', 'pharmaceutical'],
        'retail': ['retail', 'e-commerce', 'shopping', 'pos', 'inventory', 'supply chain'],
        'manufacturing': ['manufacturing', 'industrial', 'iot', 'automation', 'factory'],
        'government': ['government', 'public sector', 'federal', 'compliance', 'security'],
        'education': ['education', 'learning', 'university', 'training', 'academic']
    },
    'business_drivers': {
        'efficiency': ['cost reduction', 'efficiency', 'optimization', 'automation'],
        'scalability': ['scalability', 'scale', 'growth', 'expansion', 'high availability'],
        'security': ['security', 'compliance', 'governance', 'risk', 'audit'],
        'innovation': ['innovation', 'digital transformation', 'modernization', 'agility'],
        'reliability': ['reliability', 'resilience', 'disaster recovery', 'backup']
    },
    'stakeholders': {
        'developers': ['developers', 'dev team', 'coding', 'programming', 'software'],
        'architects': ['architects', 'solution architect', 'enterprise architect', 'design'],
        'operations': ['operations', 'ops', 'sysadmin', 'infrastructure', 'devops'],
        'business': ['business', 'executives', 'management', 'stakeholders', 'leadership'],
        'security': ['security team', 'compliance', 'infosec', 'cybersecurity']
    }
}

# Question type detection patterns
QUESTION_TYPE_PATTERNS = {
    QuestionType.DEMO_REQUEST: [
        r'\b(?:show me|give me|find|get|need|want|looking for|search for)\b.*\b(?:demo|demonstration|example|tutorial|guide|walkthrough|poc|proof of concept)\b',
        r'\bdemo\b.*\b(?:for|about|on|with|using|involving)\b',
        r'\b(?:ansible|openshift|kubernetes|container|cloud|aws|azure|automation|security|monitoring)\b.*\bdemo\b',
        r'\bhow to\b.*\b(?:demo|demonstrate|show|implement|setup|deploy|configure)\b'
    ],
    
    QuestionType.DEMO_DESCRIPTION: [
        r'\bwhat\s+is\s+(?:the\s+)?(.+?)\s+(?:demo|architecture|solution|pattern)\s+(?:about|for)?\??$',
        r'\btell me about\s+(?:the\s+)?(.+?)\s+(?:demo|architecture|solution|pattern)',
        r'\blearn more about\s+(?:the\s+)?(.+?)\s+(?:demo|architecture|solution|pattern)',
        r'\bdescribe\s+(?:the\s+)?(.+?)\s+(?:demo|architecture|solution|pattern)',
        r'\bexplain\s+(?:the\s+)?(.+?)\s+(?:demo|architecture|solution|pattern)',
        # ADD THESE NEW PATTERNS:
        r'\bwhat\s+does\s+(?:the\s+)?(.+?)\s+(?:mean|refer to|involve|include|cover)\??$',
        r'\bwhat\s+does\s+(?:the\s+)?(.+?)\s+(?:demo|architecture|solution|pattern)\s+(?:mean|refer to|involve|include|cover)\??$',
        r'\bwhat\s+is\s+meant\s+by\s+(?:the\s+)?(.+?)(?:\s+(?:demo|architecture|solution|pattern))?\??$'
    ],
    
    QuestionType.HOW_TO_GUIDE: [
        r'\b(how to|how do|how can|steps to|guide|tutorial|walkthrough|implement|setup|configure|deploy|install)\b'
    ],
    
    QuestionType.WHAT_IS_EXPLANATION: [
        r'\bwhat\s+is\s+(.+?)\??$',
        r'\bdefine\s+(.+?)$',
        r'\bexplain\s+(.+?)$',
        r'\btell me about\s+(.+?)$',
        r'\bdescribe\s+(.+?)$',
        # ADD THESE NEW PATTERNS:
        r'\bwhat\s+does\s+(.+?)\s+(?:mean|refer to|involve|include|cover)\??$',
        r'\bwhat\s+is\s+meant\s+by\s+(.+?)\??$',
        r'\bwhat\s+are\s+(.+?)\??$'
    ],
    
    QuestionType.COMPARISON: [
        r'\b(compare|versus|vs\.?|difference|better|which|alternatives|options|pros and cons|choose between)\b'
    ],
    
    QuestionType.BEST_PRACTICES: [
        r'\b(best practices|recommendations|guidelines|standards|patterns|principles|conventions|methodology)\b'
    ],
    
    QuestionType.TROUBLESHOOTING: [
        r'\b(troubleshoot|problem|issue|error|fix|debug|resolve|solution|help|broken|not working)\b'
    ],
    
    QuestionType.IMPLEMENTATION: [
        r'\b(implement|build|create|develop|architect|design|plan|strategy|construct)\b'
    ],
    
    QuestionType.TECHNOLOGY_SELECTION: [
        r'\b(choose|select|decision|evaluate|assess|which technology|tool selection|recommend)\b'
    ],
    
    QuestionType.ARCHITECTURE_REVIEW: [
        r'\b(review|evaluate|assess|analyze|audit|validate|architecture review)\b'
    ],
    
    QuestionType.METADATA_FILTER: [
        r'\b(show me assets that are|assets that are|find assets that are|list assets that are|filter by|assets on|hosted on)\b',
        r'\b(solution patterns|architecture patterns|portfolio architectures|demos|on cloud|on azure|on aws)\b',
        r'\b(producttype|product type|platform|solution|vertical|industry)\b',
        r'\b(what (assets|demos|architectures) are available|what do you have for)\b'
    ]
}

# ============================================================================
# ENHANCED ANALYZER CLASSES
# ============================================================================

class DocumentAnalyzer:
    """Analyzes documents to extract sophisticated patterns and characteristics"""
    
    def analyze_document(self, doc: Document) -> DocumentProfile:
        """Comprehensive document analysis"""
        content = doc.page_content.lower()
        filename = doc.metadata.get('filename', '')
        
        return DocumentProfile(
            filename=filename,
            document_types=self._classify_document_types(content, filename),
            technical_depth=self._assess_technical_depth(content),
            implementation_readiness=self._assess_implementation_readiness(content),
            business_relevance=self._assess_business_relevance(content),
            target_audiences=self._identify_target_audiences(content),
            technologies=self._extract_technologies(content),
            methodologies=self._extract_methodologies(content),
            industries=self._extract_industries(content),
            maturity_level=self._assess_maturity_level(content),
            key_topics=self._extract_key_topics(content)
        )
    
    def _classify_document_types(self, content: str, filename: str) -> List[DocumentType]:
        """Classify document types based on content analysis"""
        types = []
        
        # Demo indicators
        if any(indicator in content for indicator in ['demo', 'example', 'walkthrough', 'step-by-step']):
            types.append(DocumentType.HANDS_ON_DEMO)
        
        # Implementation guide indicators
        if any(indicator in content for indicator in ['implementation', 'deploy', 'configure', 'install']):
            types.append(DocumentType.IMPLEMENTATION_GUIDE)
        
        # Technical reference indicators
        if any(indicator in content for indicator in ['api', 'reference', 'documentation', 'specification']):
            types.append(DocumentType.TECHNICAL_REFERENCE)
        
        # Best practices indicators
        if any(indicator in content for indicator in ['best practice', 'recommendation', 'guideline']):
            types.append(DocumentType.BEST_PRACTICES)
        
        # Business case indicators
        if any(indicator in content for indicator in ['business', 'roi', 'value', 'benefit', 'case study']):
            types.append(DocumentType.BUSINESS_CASE)
        
        return types if types else [DocumentType.CONCEPTUAL_GUIDE]
    
    def _assess_technical_depth(self, content: str) -> float:
        """Assess technical depth (0-1 scale)"""
        technical_indicators = [
            'configuration', 'implementation', 'code', 'api', 'deployment',
            'architecture', 'technical', 'advanced', 'detailed', 'specification'
        ]
        
        matches = sum(1 for indicator in technical_indicators if indicator in content)
        return min(matches / len(technical_indicators), 1.0)
    
    def _assess_implementation_readiness(self, content: str) -> float:
        """Assess implementation readiness (0-1 scale)"""
        ready_indicators = [
            'demo', 'example', 'working', 'complete', 'production-ready',
            'tested', 'proven', 'step-by-step', 'tutorial', 'guide'
        ]
        
        matches = sum(1 for indicator in ready_indicators if indicator in content)
        return min(matches / len(ready_indicators), 1.0)
    
    def _assess_business_relevance(self, content: str) -> float:
        """Assess business relevance (0-1 scale)"""
        business_indicators = [
            'business', 'roi', 'cost', 'benefit', 'value', 'strategy',
            'competitive', 'market', 'revenue', 'efficiency'
        ]
        
        matches = sum(1 for indicator in business_indicators if indicator in content)
        return min(matches / len(business_indicators), 1.0)
    
    def _identify_target_audiences(self, content: str) -> List[str]:
        """Identify target audiences"""
        audiences = []
        
        if any(term in content for term in ['developer', 'development', 'code', 'programming']):
            audiences.append('developers')
        if any(term in content for term in ['architect', 'architecture', 'design']):
            audiences.append('architects')
        if any(term in content for term in ['business', 'executive', 'management']):
            audiences.append('business')
        if any(term in content for term in ['operations', 'ops', 'deployment', 'infrastructure']):
            audiences.append('operations')
        if any(term in content for term in ['security', 'compliance', 'governance']):
            audiences.append('security')
        
        return audiences if audiences else ['general']
    
    def _extract_technologies(self, content: str) -> List[str]:
        """Extract mentioned technologies"""
        technologies = []
        for category, tech_dict in ENHANCED_TECH_PATTERNS.items():
            for tech, patterns in tech_dict.items():
                if any(pattern in content for pattern in patterns):
                    technologies.append(tech)
        return technologies
    
    def _extract_methodologies(self, content: str) -> List[str]:
        """Extract methodologies mentioned"""
        methodologies = []
        method_patterns = [
            'agile', 'devops', 'lean', 'scrum', 'kanban', 'waterfall',
            'microservices', 'monolith', 'event-driven', 'domain-driven',
            'gitops', 'infrastructure as code', 'continuous integration'
        ]
        
        for method in method_patterns:
            if method in content:
                methodologies.append(method)
        
        return methodologies
    
    def _extract_industries(self, content: str) -> List[str]:
        """Extract industry context"""
        industries = []
        for industry, patterns in BUSINESS_CONTEXT_PATTERNS['industries'].items():
            if any(pattern in content for pattern in patterns):
                industries.append(industry)
        return industries
    
    def _assess_maturity_level(self, content: str) -> str:
        """Assess solution maturity level"""
        if any(term in content for term in ['prototype', 'proof of concept', 'experimental', 'alpha']):
            return 'prototype'
        elif any(term in content for term in ['pilot', 'beta', 'testing', 'trial']):
            return 'pilot'
        elif any(term in content for term in ['production', 'enterprise', 'stable', 'mature']):
            return 'production'
        else:
            return 'development'
    
    def _extract_key_topics(self, content: str) -> List[str]:
        """Extract key topics from content"""
        # Simple topic extraction based on frequent technical terms
        topics = []
        topic_patterns = [
            'deployment', 'security', 'monitoring', 'scaling', 'integration',
            'automation', 'migration', 'optimization', 'governance', 'compliance'
        ]
        
        for topic in topic_patterns:
            if topic in content:
                topics.append(topic)
        
        return topics

class EnhancedQueryAnalyzer:
    """Advanced query analysis with sophisticated pattern recognition"""
    
    def __init__(self):
        self.doc_analyzer = DocumentAnalyzer()
    
    def analyze_query(self, query: str) -> EnhancedQueryAnalysis:
        """Comprehensive query analysis"""
        query_lower = query.lower()
        
        question_type, confidence = self._detect_question_type_with_confidence(query_lower)
        
        return EnhancedQueryAnalysis(
            original_query=query,
            question_type=question_type,
            confidence_score=confidence,
            keywords=self._extract_advanced_keywords(query),
            technical_entities=self._extract_technical_entities(query_lower),
            business_context=self._extract_business_context(query_lower),
            urgency_indicators=self._extract_urgency_indicators(query_lower),
            complexity_level=self._assess_complexity_level(query_lower),
            response_style_preference=self._determine_response_style(query_lower),
            target_audience=self._identify_target_audience(query_lower)
        )
    
    def _detect_question_type_with_confidence(self, query: str) -> Tuple[QuestionType, float]:
        """Detect question type with confidence scoring"""
        type_scores = {}
        
        for question_type, patterns in QUESTION_TYPE_PATTERNS.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, query, re.IGNORECASE))
                score += matches
            type_scores[question_type] = score
        
        if not any(type_scores.values()):
            return QuestionType.USE_CASE_DISCOVERY, 0.5
        
        # Ensure we have valid scores before calling max
        valid_scores = {k: v for k, v in type_scores.items() if v > 0}
        if not valid_scores:
            return QuestionType.USE_CASE_DISCOVERY, 0.5
            
        best_type = max(valid_scores.items(), key=lambda x: x[1])[0]
        max_score = valid_scores[best_type]
        confidence = min(max_score / 2.0, 1.0)  # Normalize confidence
        
        return best_type, confidence
    
    def _extract_advanced_keywords(self, query: str) -> List[str]:
        """Extract keywords with technical term prioritization"""
        # Technical terms get priority
        technical_terms = []
        for category, tech_dict in ENHANCED_TECH_PATTERNS.items():
            for tech, patterns in tech_dict.items():
                for pattern in patterns:
                    if pattern in query.lower():
                        technical_terms.append(pattern)
        
        # Extract regular keywords
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must', 'shall'
        }
        
        words = re.findall(r'\b[\w\-]+\b', query.lower())
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Combine with technical terms having priority
        return technical_terms + [k for k in keywords if k not in technical_terms]
    
    def _extract_technical_entities(self, query: str) -> Dict[str, List[str]]:
        """Extract technical entities by category"""
        entities = {}
        
        for category, tech_dict in ENHANCED_TECH_PATTERNS.items():
            found_entities = []
            for tech, patterns in tech_dict.items():
                if any(pattern in query for pattern in patterns):
                    found_entities.append(tech)
            if found_entities:
                entities[category] = found_entities
        
        return entities
    
    def _extract_business_context(self, query: str) -> Dict[str, Any]:
        """Extract business context from query"""
        context = {}
        
        for context_type, context_dict in BUSINESS_CONTEXT_PATTERNS.items():
            found_context = []
            for item, patterns in context_dict.items():
                if any(pattern in query for pattern in patterns):
                    found_context.append(item)
            if found_context:
                context[context_type] = found_context
        
        return context
    
    def _extract_urgency_indicators(self, query: str) -> List[str]:
        """Extract urgency indicators"""
        urgency_patterns = [
            'urgent', 'asap', 'immediately', 'quickly', 'fast', 'emergency',
            'critical', 'priority', 'deadline', 'rush'
        ]
        
        return [pattern for pattern in urgency_patterns if pattern in query]
    
    def _assess_complexity_level(self, query: str) -> str:
        """Assess query complexity level"""
        if any(word in query for word in ['simple', 'basic', 'beginner', 'easy', 'getting started']):
            return 'basic'
        elif any(word in query for word in ['advanced', 'complex', 'enterprise', 'sophisticated', 'production']):
            return 'advanced'
        else:
            return 'intermediate'
    
    def _determine_response_style(self, query: str) -> str:
        """Determine preferred response style"""
        if any(word in query for word in ['quick', 'brief', 'summary', 'overview']):
            return 'concise'
        elif any(word in query for word in ['detailed', 'comprehensive', 'thorough', 'in-depth']):
            return 'detailed'
        elif any(word in query for word in ['step', 'guide', 'tutorial', 'walkthrough']):
            return 'step_by_step'
        else:
            return 'balanced'

    def extract_metadata_criteria(self, query: str) -> Dict[str, str]:
        """
        Extract metadata filtering criteria from user query.
        
        Args:
            query: User query string
            
        Returns:
            Dictionary of metadata criteria to filter by
        """
        query_lower = query.lower()
        criteria = {}
        
        # ProductType patterns
        if any(term in query_lower for term in ['solution pattern', 'architecture pattern', 'portfolio architecture']):
            criteria['product_type'] = 'Portfolio Architecture'
        elif any(term in query_lower for term in ['demo', 'demonstration']):
            criteria['product_type'] = 'Demo'
        elif any(term in query_lower for term in ['ai blueprint', 'aiblueprint']):
            criteria['product_type'] = 'AIBlueprint'
        
        # Platform patterns  
        if any(term in query_lower for term in ['azure', 'microsoft azure']):
            criteria['platform'] = 'Azure'
        elif any(term in query_lower for term in ['aws', 'amazon', 'amazon web services']):
            criteria['platform'] = 'AWS'
        elif any(term in query_lower for term in ['cloud', 'hybrid cloud', 'multi cloud']):
            criteria['platform'] = 'Cloud'
        elif any(term in query_lower for term in ['openshift', 'red hat openshift']):
            criteria['platform'] = 'OpenShift'
        elif any(term in query_lower for term in ['rhel', 'red hat enterprise linux']):
            criteria['platform'] = 'RHEL'
        
        # Solution patterns
        if any(term in query_lower for term in ['automation', 'ansible']):
            criteria['solution'] = 'Automation'
        elif any(term in query_lower for term in ['ai', 'artificial intelligence', 'machine learning']):
            criteria['solution'] = 'AI'
        elif any(term in query_lower for term in ['application platform', 'app platform']):
            criteria['solution'] = 'ApplicationPlatform'
        elif any(term in query_lower for term in ['data', 'data management', 'database']):
            criteria['solution'] = 'Data'
        
        # Vertical patterns
        if any(term in query_lower for term in ['healthcare', 'medical', 'hospital']):
            criteria['vertical'] = 'Healthcare'
        elif any(term in query_lower for term in ['financial', 'banking', 'finance']):
            criteria['vertical'] = 'Financial'
        elif any(term in query_lower for term in ['retail', 'ecommerce', 'commerce']):
            criteria['vertical'] = 'Retail'
        elif any(term in query_lower for term in ['manufacturing', 'industrial']):
            criteria['vertical'] = 'Manufacturing'
        
        # Asset type patterns (for more granular filtering)
        if any(term in query_lower for term in ['demo assets', 'demonstration assets']):
            criteria['asset_type'] = 'demo'
        elif any(term in query_lower for term in ['architecture assets', 'architectural assets']):
            criteria['asset_type'] = 'architecture'
        
        return criteria

    def is_metadata_filtering_query(self, query: str) -> bool:
        """
        Determine if the query is asking for metadata-based filtering.
        
        Args:
            query: User query string
            
        Returns:
            True if query requests metadata filtering, False otherwise
        """
        query_lower = query.lower()
        
        # Check for filtering trigger words
        filter_triggers = [
            'show me assets that are', 'assets that are', 'find assets that are',
            'list assets', 'filter by', 'assets on', 'hosted on',
            'what assets', 'what demos', 'what architectures',
            'assets for', 'demos for', 'architectures for'
        ]
        
        # Check for metadata field references
        metadata_references = [
            'solution pattern', 'architecture pattern', 'portfolio architecture',
            'producttype', 'product type', 'platform', 'solution', 'vertical',
            'on cloud', 'on azure', 'on aws', 'demos', 'ai blueprint'
        ]
        
        has_filter_trigger = any(trigger in query_lower for trigger in filter_triggers)
        has_metadata_reference = any(ref in query_lower for ref in metadata_references)
        
        return has_filter_trigger or has_metadata_reference
    
    def _identify_target_audience(self, query: str) -> List[str]:
        """Identify target audience from query"""
        audiences = []
        
        for audience, patterns in BUSINESS_CONTEXT_PATTERNS['stakeholders'].items():
            if any(pattern in query for pattern in patterns):
                audiences.append(audience)
        
        return audiences if audiences else ['general']

# ============================================================================
# RESPONSE GENERATION TEMPLATES
# ============================================================================

RESPONSE_TEMPLATES = {
    QuestionType.DEMO_REQUEST: {
        'system_prompt': """You are a hands-on demonstration specialist. Focus on practical examples, working demos, and implementation-ready content. Prioritize assets that show real working examples.""",
        'context_focus': 'implementation_readiness',
        'preferred_doc_types': [DocumentType.HANDS_ON_DEMO, DocumentType.IMPLEMENTATION_GUIDE]
    },
    
    QuestionType.DEMO_DESCRIPTION: {
        'system_prompt': """You are a demo description specialist. Provide brief, clear 2-sentence summaries of what specific demos are about. Focus on explaining what the demo demonstrates and its key learning objectives.""",
        'context_focus': 'implementation_readiness',
        'preferred_doc_types': [DocumentType.HANDS_ON_DEMO, DocumentType.IMPLEMENTATION_GUIDE]
    },
    
    QuestionType.HOW_TO_GUIDE: {
        'system_prompt': """You are an implementation guide specialist. Focus on step-by-step instructions, practical guidance, and actionable implementation approaches.""",
        'context_focus': 'technical_depth',
        'preferred_doc_types': [DocumentType.IMPLEMENTATION_GUIDE, DocumentType.TECHNICAL_REFERENCE]
    },
    
    QuestionType.WHAT_IS_EXPLANATION: {
        'system_prompt': """You are a technical educator. Focus on clear explanations, definitions, and conceptual understanding. Make complex topics accessible and well-explained.""",
        'context_focus': 'business_relevance',
        'preferred_doc_types': [DocumentType.CONCEPTUAL_GUIDE, DocumentType.TECHNICAL_REFERENCE]
    },
    
    QuestionType.COMPARISON: {
        'system_prompt': """You are a technology analyst. Focus on comparative analysis, trade-offs, and decision-making criteria. Help users understand pros, cons, and selection criteria.""",
        'context_focus': 'technical_depth',
        'preferred_doc_types': [DocumentType.COMPARISON_ANALYSIS, DocumentType.BEST_PRACTICES]
    },
    
    QuestionType.BEST_PRACTICES: {
        'system_prompt': """You are a best practices consultant. Focus on proven approaches, industry standards, and recommended patterns. Emphasize mature, tested solutions.""",
        'context_focus': 'business_relevance',
        'preferred_doc_types': [DocumentType.BEST_PRACTICES, DocumentType.TECHNICAL_REFERENCE]
    },
    
    QuestionType.TROUBLESHOOTING: {
        'system_prompt': """You are a troubleshooting specialist. Focus on problem resolution, debugging approaches, and solution guidance. Prioritize practical fixes.""",
        'context_focus': 'implementation_readiness',
        'preferred_doc_types': [DocumentType.TROUBLESHOOTING, DocumentType.IMPLEMENTATION_GUIDE]
    },
    
    QuestionType.METADATA_FILTER: {
        'system_prompt': """You are an asset catalog specialist. Focus on organizing and filtering architecture assets based on metadata attributes like ProductType, Platform, Solution, and Vertical. Provide clear lists organized by the requested criteria.""",
        'context_focus': 'business_relevance',
        'preferred_doc_types': [DocumentType.CONCEPTUAL_GUIDE, DocumentType.HANDS_ON_DEMO, DocumentType.TECHNICAL_REFERENCE]
    }
}

# ============================================================================
# ENHANCED CHATBOT CLASS
# ============================================================================

class ArchBotTwoEnhanced:
    """Enhanced Architecture Asset Intelligence with sophisticated pattern recognition"""
    
    def __init__(self, db_path: str, collection_name: str, api_key: str):
        """Initialize enhanced chatbot"""
        self.db_path = db_path
        self.collection_name = collection_name
        
        # Core components
        self.embedder = Embedder(api_key)
        self.vector_store = ChromaStore(db_path, collection_name)
        self.retriever = Retriever(self.embedder, self.vector_store)
        self.query_analyzer = EnhancedQueryAnalyzer()
        self.llm_client = GeminiClient(api_key, temperature=0.1)
        
        print(f"🚀 Enhanced ArchBotTwo initialized!")
        print(f"📊 Database: {os.path.basename(db_path)}")
        print(f"🎯 Enhanced Features: Advanced pattern recognition, question type detection, tailored responses")
    
    def search_and_respond(self, query: str, top_k: int = 8) -> str:
        """Enhanced search with sophisticated analysis and tailored responses"""
        try:
            # Comprehensive query analysis
            analysis = self.query_analyzer.analyze_query(query)
            
            print(f"🔍 Detected: {analysis.question_type.value} (confidence: {analysis.confidence_score:.2f})")
            if analysis.technical_entities:
                print(f"🔧 Technical focus: {list(analysis.technical_entities.keys())}")
            
            # Check if this is a metadata filtering query
            if (analysis.question_type == QuestionType.METADATA_FILTER or 
                self.query_analyzer.is_metadata_filtering_query(query)):
                
                return self._handle_metadata_filtering_query(query, analysis, top_k)
            
            # Retrieve documents (standard flow)
            retrieved_docs = self.retriever.retrieve(query, top_k=top_k)
            
            if not retrieved_docs:
                return self._generate_no_results_response(analysis)
            
            # Deduplicate documents by filename to avoid showing same file multiple times
            unique_docs = []
            seen_filenames = set()
            
            for doc in retrieved_docs:
                filename = doc.metadata.get('filename', '')
                if filename not in seen_filenames:
                    unique_docs.append(doc)
                    seen_filenames.add(filename)
            
            # Separate reference-only documents from sourceable documents
            sourceable_docs = []
            reference_only_docs = []
            
            for doc in unique_docs:
                if doc.metadata.get('reference_only', False):
                    reference_only_docs.append(doc)
                else:
                    sourceable_docs.append(doc)
            
            print(f"📚 Found {len(sourceable_docs)} sourceable documents, {len(reference_only_docs)} reference-only documents")
            
            # Analyze documents and create profiles for both types
            sourceable_profiles = [self.query_analyzer.doc_analyzer.analyze_document(doc) for doc in sourceable_docs]
            reference_profiles = [self.query_analyzer.doc_analyzer.analyze_document(doc) for doc in reference_only_docs]
            
            # Generate tailored response (reference-only docs contribute to context but not sources)
            response = self._generate_tailored_response(query, analysis, sourceable_docs, sourceable_profiles, reference_only_docs, reference_profiles)
            
            return response
            
        except Exception as e:
            return f"❌ Error processing query: {str(e)}"


    
    def _generate_tailored_response(self, query: str, analysis: EnhancedQueryAnalysis, 
                                   sourceable_docs: List[Document], sourceable_profiles: List[DocumentProfile],
                                   reference_only_docs: List[Document], reference_profiles: List[DocumentProfile]) -> str:
        """Generate response tailored to question type and context"""
        
        question_type = analysis.question_type
        template = RESPONSE_TEMPLATES.get(question_type, RESPONSE_TEMPLATES[QuestionType.DEMO_REQUEST])
        
        # Rank documents based on question type preferences
        ranked_docs_profiles = self._rank_by_question_type(sourceable_docs, sourceable_profiles, analysis, template)
        
        # Create enhanced context
        context = self._create_enhanced_context(ranked_docs_profiles, analysis)
        
        # Add reference-only documents to context (but not sources)
        if reference_only_docs:
            reference_context = self._create_reference_context(reference_only_docs, reference_profiles)
            context += "\n\n=== REFERENCE-ONLY DOCUMENTS (FOR CONTEXT ONLY, DO NOT SHOW AS SOURCES) ===\n" + reference_context
        
        # Build tailored prompt - Special handling for "what is" questions
        system_prompt = template['system_prompt']
        
        style_instruction = {
            'concise': "Keep responses brief and to the point.",
            'detailed': "Provide comprehensive, thorough explanations.",
            'step_by_step': "Structure response with clear, actionable steps.",
            'balanced': "Provide balanced detail appropriate to the question."
        }.get(analysis.response_style_preference, "")
        
        # Special format for "what is" explanation questions
        if question_type == QuestionType.WHAT_IS_EXPLANATION:
            full_prompt = f"""{system_prompt}

{style_instruction}

Question Analysis:
- Type: {question_type.value} (confidence: {analysis.confidence_score:.2f})
- Technical Entities: {analysis.technical_entities}
- Business Context: {analysis.business_context}
- Complexity Level: {analysis.complexity_level}
- Target Audience: {analysis.target_audience}

Enhanced Document Context:
{context}

User Query: {query}

You MUST respond in this EXACT format for "what is" questions:

[Provide a brief, clear definition of the concept in 1-2 sentences that directly answers "what is X"]

If you want to learn more, check out this architecture: **[Source Name]** ([Asset Type])
*File: [Filename]*

Requirements:
- Keep the definition brief and focused (1-2 sentences maximum)
- Choose only ONE most relevant architecture resource for further learning
- Use the TITLE field from document context for [Source Name]
- Use the ASSET_TYPE field for [Asset Type]
- Use the Filename field for [Filename]
- No additional description of the architecture - just point to it for further learning
"""
        # Special format for demo description questions
        elif question_type == QuestionType.DEMO_DESCRIPTION:
            full_prompt = f"""{system_prompt}

{style_instruction}

Question Analysis:
- Type: {question_type.value} (confidence: {analysis.confidence_score:.2f})
- Technical Entities: {analysis.technical_entities}
- Business Context: {analysis.business_context}
- Complexity Level: {analysis.complexity_level}
- Target Audience: {analysis.target_audience}

Enhanced Document Context:
{context}

User Query: {query}

You MUST respond in this EXACT format for demo description questions:

**For "learn more" requests (containing "learn more about", "want to learn more", "tell me more"):**
Of course! That [**[Source Name]**]([URL]) [demo/architecture] is about [provide 1-2 brief sentences describing what this demonstrates and its key value. Keep it concise and focused.]

**For other demo description questions:**
The [**[Source Name]**]([URL]) demo [provide 1-2 brief sentences describing what this demo demonstrates and its key value. Keep it concise and focused.]

Note: If no URL is available for a document (URL field is empty), use these formats instead:
- Learn more: Of course! That **[Source Name]** [demo/architecture] is about [description]
- Other: The **[Source Name]** demo [description]

Requirements:
- DETECT if user query contains "learn more", "want to learn more", or "tell me more" patterns
- For learn more requests: Start with "Of course! That [Name] [demo/architecture] is about..."
- For regular requests: Start with "The [Name] demo..."
- Use "demo" or "architecture" based on the asset type in the document context
- Use the TITLE field from document context for [Source Name] 
- Use the exact URL field from document context for [URL] - do not modify it
- Follow with 1-2 brief, concise sentences maximum
- Focus on what the demo/architecture shows and its main benefit/learning objective
- Be specific but concise - avoid lengthy explanations
- Choose the most relevant document from the context
"""
        # Special format for comparison questions
        elif question_type == QuestionType.COMPARISON:
            full_prompt = f"""{system_prompt}

{style_instruction}

Question Analysis:
- Type: {question_type.value} (confidence: {analysis.confidence_score:.2f})
- Technical Entities: {analysis.technical_entities}
- Business Context: {analysis.business_context}
- Complexity Level: {analysis.complexity_level}
- Target Audience: {analysis.target_audience}

Enhanced Document Context:
{context}

User Query: {query}

You MUST respond in this EXACT format for comparison questions:

Here's a quick comparison:

**When to Choose Each:**
• Choose [Option 1] when: [business/technical reason - cost, features, integrations]
• Choose [Option 2] when: [business/technical reason - cost, features, integrations]

**Related Assets:**
1. **[Source Name]** ([Asset Type]) - [3-4 word explanation]
   *File: [Filename]*
2. **[Source Name]** ([Asset Type]) - [3-4 word explanation] [Only if 2+ documents available]
   *File: [Filename]*

Requirements:
- Focus on BUSINESS/TECHNICAL reasons (cost, performance, features, integrations, compliance)
- NEVER use circular logic like "choose AWS when you need AWS"
- Give actual decision criteria like "lower costs", "better enterprise integrations", "stronger compliance", etc.
- Use the TITLE field from document context for [Source Name]
- Use the ASSET_TYPE field for [Asset Type]
- Use the Filename field for [Filename]
- Asset explanations must be 3-4 words maximum
- Maximum 2 related assets to keep focused
- Be concise and actionable
- Consider user's technical level: {analysis.complexity_level}
- Match response style: {analysis.response_style_preference}
"""
        else:
            # Standard format for all other question types
            full_prompt = f"""{system_prompt}

{style_instruction}

Question Analysis:
- Type: {question_type.value} (confidence: {analysis.confidence_score:.2f})
- Technical Entities: {analysis.technical_entities}
- Business Context: {analysis.business_context}
- Complexity Level: {analysis.complexity_level}
- Target Audience: {analysis.target_audience}

Enhanced Document Context:
{context}

User Query: {query}

You MUST respond in this EXACT format:

Here are [number] you should check out!

1. **[Source Name]** ([Asset Type]) - [Brief relevance explanation considering question type]
   *File: [Filename]*
2. **[Source Name]** ([Asset Type]) - [Brief relevance explanation considering question type] [Only if 2+ documents available]
   *File: [Filename]*
3. **[Source Name]** ([Asset Type]) - [Brief relevance explanation considering question type] [Only if 3+ documents available]
   *File: [Filename]*

Requirements:
- Tailor response to question type: {question_type.value}
- Consider user's technical level: {analysis.complexity_level}
- Match response style: {analysis.response_style_preference}
- Focus on most relevant document characteristics for this question type
- CRITICAL: For [Source Name], use the value from "TITLE:" field in each document context
- For [Asset Type], use the value from "ASSET_TYPE:" field in each document context
- For [Filename], use the value from "- Filename:" field in each document context
- Example: If context shows "TITLE: Event Driven Automation", "ASSET_TYPE: demo", and "- Filename: event-driven-automation.adoc", write:
  **Event Driven Automation** (demo) - [Brief relevance explanation]
  *File: event-driven-automation.adoc*
- Do NOT use "Document 1", "Document 2" etc. as source names - use the actual titles from TITLE field!
- FLEXIBILITY: Only show as many sources as are available in the context. Don't create fake entries to reach 3 sources.
- REFERENCE-ONLY DOCUMENTS: Documents marked as "REFERENCE-ONLY" should be used for context and knowledge but NEVER shown in the "Top Related Sources" section. Only use regular sourceable documents for sources.
- GRAMMAR: Replace [number] with the actual count. Use "Here is 1" for singular, "Here are X" for plural (e.g., "Here is 1 you should check out!" or "Here are 2 you should check out!")
"""
        
        response = self.llm_client.generate_response(full_prompt, max_tokens=2500)
        return response if response else "Error generating tailored response"
    
    def _handle_metadata_filtering_query(self, query: str, analysis: EnhancedQueryAnalysis, top_k: int) -> str:
        """Handle metadata filtering queries specially"""
        
        # Extract metadata criteria from the query
        criteria = self.query_analyzer.extract_metadata_criteria(query)
        
        print(f"🏷️ Metadata criteria extracted: {criteria}")
        
        if not criteria:
            # If no specific criteria found, provide general guidance
            return self._generate_metadata_help_response()
        
        # Get assets matching the criteria
        try:
            if len(criteria) == 1 and 'product_type' in criteria:
                # Pure metadata filtering without semantic search
                matched_docs = self.retriever.get_assets_by_criteria(criteria, limit=15)
            else:
                # Combined semantic search with metadata filtering
                matched_docs = self.retriever.retrieve_by_metadata(query, criteria, top_k=15)
        except Exception as e:
            print(f"Error in metadata filtering: {e}")
            return f"❌ Error filtering assets: {str(e)}"
        
        if not matched_docs:
            return self._generate_no_metadata_results_response(criteria)
        
        # Deduplicate by filename
        unique_docs = []
        seen_filenames = set()
        
        for doc in matched_docs:
            filename = doc.metadata.get('filename', '')
            if filename not in seen_filenames:
                unique_docs.append(doc)
                seen_filenames.add(filename)
        
        # Limit to reasonable number for display
        display_docs = unique_docs[:10]
        
        # Separate reference-only from sourceable
        sourceable_docs = []
        reference_only_docs = []
        
        for doc in display_docs:
            if doc.metadata.get('reference_only', False):
                reference_only_docs.append(doc)
            else:
                sourceable_docs.append(doc)
        
        print(f"📚 Found {len(sourceable_docs)} sourceable documents, {len(reference_only_docs)} reference-only documents")
        
        # Generate specialized metadata response
        return self._generate_metadata_filtering_response(query, criteria, sourceable_docs, reference_only_docs)

    def _generate_metadata_filtering_response(self, query: str, criteria: Dict[str, str], 
                                             sourceable_docs: List[Document], 
                                             reference_only_docs: List[Document]) -> str:
        """Generate response for metadata filtering queries"""
        
        # Create context from matched documents
        context_parts = []
        
        # Add sourceable documents
        for i, doc in enumerate(sourceable_docs):
            real_title = doc.metadata.get('title', doc.metadata.get('display_title', doc.metadata.get('filename', 'Unknown')))
            url = doc.metadata.get('url', '')
            summary = doc.metadata.get('summary', '')
            product_type = doc.metadata.get('product_type', 'Unknown')
            platform = doc.metadata.get('platform', '')
            solution = doc.metadata.get('solution', '')
            vertical = doc.metadata.get('vertical', '')
            
            context_part = f"""
Document {i+1}: {real_title}
TITLE: {real_title}
ASSET_TYPE: {doc.metadata.get('asset_type', 'unknown')}
URL: {url}
PRODUCT_TYPE: {product_type}
PLATFORM: {platform}
SOLUTION: {solution}
VERTICAL: {vertical}
- Filename: {doc.metadata.get('filename', 'unknown')}
- Summary: {summary[:200] if summary else 'No summary available'}...
- Content Preview: {doc.page_content[:150]}...
"""
            context_parts.append(context_part)
        
        context = "\n".join(context_parts)
        
        # Build prompt for metadata filtering
        criteria_str = ", ".join([f"{k}: {v}" for k, v in criteria.items()])
        
        full_prompt = f"""You are an architecture asset catalog specialist. The user is looking for assets that match specific metadata criteria.

User Query: {query}
Metadata Criteria: {criteria_str}

Matching Assets Context:
{context}

Provide a helpful response that:
1. Acknowledges the specific criteria they're looking for
2. Lists the matching assets in a clear, organized format
3. Uses the format: **[Title]** ([Asset Type]) - Brief description
   *File: [Filename]*

Focus on organizing the results by the metadata criteria they specified (ProductType, Platform, Solution, etc.).

CRITICAL: For [Title], use the value from "TITLE:" field in each document context.
For [Asset Type], use the value from "ASSET_TYPE:" field.
For [Filename], use the "- Filename:" field.

If they asked for demos, emphasize the hands-on nature. If they asked for architectures, emphasize the design patterns.
Keep descriptions brief but informative.
"""
        
        response = self.llm_client.generate_response(full_prompt, max_tokens=2000)
        return response if response else "Error generating metadata filtering response"

    def _generate_metadata_help_response(self) -> str:
        """Generate help response when no specific criteria found"""
        metadata_summary = self.retriever.get_metadata_summary()
        
        return f"""I can help you find architecture assets by specific criteria! Here are the available filters:

**ProductType:** {', '.join(metadata_summary['product_types'])}
**Platforms:** {', '.join(metadata_summary['platforms'])}
**Solutions:** {', '.join(metadata_summary['solutions'])}
**Verticals:** {', '.join(metadata_summary['verticals'])}

Try asking something like:
- "Show me assets that are demos"
- "Find assets on Azure platform" 
- "What automation solution assets do you have?"
- "List healthcare vertical assets"
- "Show me AI solution demos"

You can also combine criteria like "Show me demos for automation on AWS"
"""

    def _generate_no_metadata_results_response(self, criteria: Dict[str, str]) -> str:
        """Generate response when no assets match the metadata criteria"""
        criteria_str = ", ".join([f"{k}: {v}" for k, v in criteria.items()])
        
        return f"""I couldn't find any assets matching your criteria: {criteria_str}

Try:
- Using broader criteria (e.g., just "demos" instead of specific platform)
- Checking available options with "what assets are available?"
- Asking for a general topic and I'll find the best matches

Would you like me to show you what assets are available in any of these categories?
"""
    
    def _rank_by_question_type(self, documents: List[Document], profiles: List[DocumentProfile], 
                              analysis: EnhancedQueryAnalysis, template: Dict) -> List[Tuple[Document, DocumentProfile]]:
        """Rank documents based on question type preferences"""
        
        doc_profile_pairs = list(zip(documents, profiles))
        context_focus = template.get('context_focus', 'technical_depth')
        preferred_types = template.get('preferred_doc_types', [])
        
        def score_document(doc_profile_pair):
            doc, profile = doc_profile_pair
            score = 0.0
            
            # Base semantic similarity
            base_similarity = doc.metadata.get('similarity_score', 0.0)
            score += base_similarity * 0.4
            
            # Document type preference bonus
            for doc_type in profile.document_types:
                if doc_type in preferred_types:
                    score += 0.2
            
            # Context focus bonus
            if context_focus == 'technical_depth':
                score += profile.technical_depth * 0.2
            elif context_focus == 'implementation_readiness':
                score += profile.implementation_readiness * 0.2
            elif context_focus == 'business_relevance':
                score += profile.business_relevance * 0.2
            
            # Complexity matching
            if analysis.complexity_level == 'basic' and profile.technical_depth < 0.5:
                score += 0.1
            elif analysis.complexity_level == 'advanced' and profile.technical_depth > 0.7:
                score += 0.1
            
            # Target audience matching
            if any(audience in profile.target_audiences for audience in analysis.target_audience):
                score += 0.1
            
            return score
        
        return sorted(doc_profile_pairs, key=score_document, reverse=True)
    
    def _create_enhanced_context(self, ranked_docs_profiles: List[Tuple[Document, DocumentProfile]], 
                                analysis: EnhancedQueryAnalysis) -> str:
        """Create enhanced context with document analysis using REAL TITLES"""
        context_parts = []
        
        for i, (doc, profile) in enumerate(ranked_docs_profiles[:5]):  # Top 5 documents
            # Extract real title from metadata
            real_title = doc.metadata.get('title', doc.metadata.get('display_title', profile.filename))
            
            context_part = f"""
        Document {i+1}: {real_title}
        TITLE: {real_title}
        ASSET_TYPE: {doc.metadata.get('asset_type', 'unknown')}
        - Filename: {profile.filename} 
        - Document Types: {[dt.value for dt in profile.document_types]}
        - Technical Depth: {profile.technical_depth:.2f}
        - Implementation Readiness: {profile.implementation_readiness:.2f}
        - Business Relevance: {profile.business_relevance:.2f}
        - Target Audiences: {profile.target_audiences}
        - Key Technologies: {profile.technologies[:3]}
        - Summary: {doc.metadata.get('summary', 'No summary available')[:100]}...
        - Content Preview: {doc.page_content[:200]}...
        """
            context_parts.append(context_part)
        
        return "\n".join(context_parts)
    
    def _create_reference_context(self, reference_docs: List[Document], reference_profiles: List[DocumentProfile]) -> str:
        """Create reference context for reference-only documents"""
        context_parts = []
        
        for i, (doc, profile) in enumerate(zip(reference_docs, reference_profiles)):
            # Extract real title from metadata
            real_title = doc.metadata.get('title', doc.metadata.get('display_title', profile.filename))
            
            context_part = f"""
         REFERENCE-ONLY Document {i+1}: {real_title}
         TITLE: {real_title}
         ASSET_TYPE: {doc.metadata.get('asset_type', 'unknown')}
         STATUS: REFERENCE-ONLY (DO NOT SHOW AS SOURCE)
         - Filename: {profile.filename} 
         - Document Types: {[dt.value for dt in profile.document_types]}
         - Technical Depth: {profile.technical_depth:.2f}
         - Implementation Readiness: {profile.implementation_readiness:.2f}
         - Business Relevance: {profile.business_relevance:.2f}
         - Target Audiences: {profile.target_audiences}
         - Key Technologies: {profile.technologies[:3]}
         - Summary: {doc.metadata.get('summary', 'No summary available')[:100]}...
         - Content Preview: {doc.page_content[:200]}...
         """
            context_parts.append(context_part)
        
        return "\n".join(context_parts)
    
    def _generate_no_results_response(self, analysis: EnhancedQueryAnalysis) -> str:
        """Enhanced no-results response with context analysis"""
        suggestions = []
        
        if analysis.technical_entities:
            entity_list = [f"{cat}: {', '.join(entities[:2])}" for cat, entities in analysis.technical_entities.items()]
            suggestions.append(f"Try broader terms for: {'; '.join(entity_list)}")
        
        if analysis.business_context:
            context_list = [f"{cat}: {', '.join(ctx[:2])}" for cat, ctx in analysis.business_context.items()]
            suggestions.append(f"Consider related contexts: {'; '.join(context_list)}")
        
        if analysis.question_type == QuestionType.DEMO_REQUEST:
            suggestions.append("Try searching for 'implementation guide' or 'tutorial' instead")
        elif analysis.question_type == QuestionType.COMPARISON:
            suggestions.append("Try searching for individual technologies, then compare results")
        
        suggestion_text = "\n".join(f"• {s}" for s in suggestions) if suggestions else "• Try different keywords or broader terms"
        
        return f"""No relevant architecture assets found for your {analysis.question_type.value} query. The enhanced analysis detected your technical focus and business context but couldn't locate matching content in the current database.

Here are 3 suggestions you should check out!
1. **No matches found** (guidance) - Consider the suggestions below for better results
2. **Query refinement needed** (guidance) - Try alternative keywords or question phrasing
3. **Database limitation** (info) - Current database may not contain relevant assets

**Enhanced Analysis Results:**
- Question Type: {analysis.question_type.value} (confidence: {analysis.confidence_score:.2f})
- Technical Entities: {list(analysis.technical_entities.keys()) if analysis.technical_entities else 'None detected'}
- Complexity Level: {analysis.complexity_level}

**💡 Suggestions:**
{suggestion_text}
"""
    
    def run_interactive_chat(self):
        """Enhanced interactive chat with sophisticated features"""
        print("""
🚀 Enhanced ArchBotTwo - Advanced Pattern Recognition & Response Tailoring! 🚀

✨ New Enhanced Features:
   🔍 Sophisticated question type detection (10 types with confidence scoring)
   📊 Advanced document analysis (technical depth, readiness, audience targeting)
   🎯 Tailored response generation for each question type
   🧠 Enhanced business context and technical entity recognition
   📈 Adaptive response styles based on user preferences

🔥 Try Different Question Types:
   • Demo Request: "I want a demo for cloud adoption"
   • How-To Guide: "How do I implement kubernetes deployment?"
   • Explanation: "What is hybrid cloud architecture?"
   • Comparison: "Compare microservices vs monolith architectures"
   • Best Practices: "Best practices for container security"
   • Tech Selection: "Which database technology for analytics?"

💡 Advanced Features:
   • Question confidence scoring
   • Document characteristic analysis
   • Target audience identification
   • Response style adaptation
   • Business context recognition

Type 'quit' to exit.
""")
        
        while True:
            try:
                user_input = input("\n🤖 Enhanced ArchBotTwo: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Thanks for using Enhanced ArchBotTwo! Happy architecting!")
                    break
                
                print(f"\n🔍 Enhanced analysis in progress...")
                response = self.search_and_respond(user_input)
                print(f"\n{response}")
                print("=" * 80)
                
            except KeyboardInterrupt:
                print("\n👋 Thanks for using Enhanced ArchBotTwo!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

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

def main():
    """Main function for Enhanced ArchBotTwo"""
    try:
        settings = Settings()
        
        result = find_latest_vectordb(DEFAULT_VECTORDB_PATH)
        if not result:
            print(f"❌ No vector databases found in: {DEFAULT_VECTORDB_PATH}")
            print(f"💡 Create one first using: python Create_VectorDB.py")
            return
        
        db_path, collection_name = result
        print(f"Using database: {os.path.basename(db_path)}")
        print("=" * 80)
        
        # Initialize and run Enhanced ArchBotTwo
        archbot = ArchBotTwoEnhanced(db_path, collection_name, settings.gemini_api_key)
        archbot.run_interactive_chat()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()