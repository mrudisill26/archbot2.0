"""Document retriever using embeddings and vector store."""

from typing import List, Dict, Any, Optional
from langchain_core.documents import Document
from ..processing.embedder import Embedder
from .chroma_store import ChromaStore


class Retriever:
    """Retrieves relevant documents based on query embeddings."""
    
    def __init__(self, embedder: Embedder, vector_store: ChromaStore):
        """
        Initialize the retriever.
        
        Args:
            embedder: Embedder instance for creating query embeddings
            vector_store: ChromaStore instance for searching documents
        """
        self.embedder = embedder
        self.vector_store = vector_store
    
    def retrieve(self, query: str, top_k: int = 5, min_similarity: float = 0.0) -> List[Document]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: Query string
            top_k: Number of documents to retrieve
            min_similarity: Minimum similarity threshold (0.0 to 1.0)
            
        Returns:
            List of relevant Document objects
        """
        # Create embedding for the query
        query_embedding = self.embedder.embed_query(query)
        if not query_embedding:
            print("Failed to create query embedding")
            return []
        
        # Search vector store
        results = self.vector_store.search(query_embedding, top_k)
        
        # Filter by minimum similarity and convert to Document objects
        documents = []
        for result in results:
            if result['similarity'] >= min_similarity:
                # Create Document object
                doc = Document(
                    page_content=result['document'],
                    metadata={
                        **result['metadata'],
                        'similarity_score': result['similarity'],
                        'distance': result['distance'],
                        'retrieval_query': query
                    }
                )
                documents.append(doc)
        
        print(f"Retrieved {len(documents)} documents for query: '{query[:50]}...'")
        return documents
    
    def retrieve_with_sources(self, query: str, top_k: int = 5, min_similarity: float = 0.0) -> Dict[str, Any]:
        """
        Retrieve documents with detailed source information.
        
        Args:
            query: Query string
            top_k: Number of documents to retrieve
            min_similarity: Minimum similarity threshold
            
        Returns:
            Dictionary with documents and source information
        """
        documents = self.retrieve(query, top_k, min_similarity)
        
        # Group documents by source file
        sources = {}
        for doc in documents:
            source = doc.metadata.get('source', 'unknown')
            if source not in sources:
                sources[source] = []
            sources[source].append(doc)
        
        return {
            'query': query,
            'documents': documents,
            'sources': sources,
            'total_results': len(documents),
            'unique_sources': len(sources)
        }
    
    def get_context_for_query(self, query: str, top_k: int = 5, max_context_length: int = 4000) -> str:
        """
        Retrieve documents and format them as context for LLM.
        
        Args:
            query: Query string
            top_k: Number of documents to retrieve
            max_context_length: Maximum length of context in characters
            
        Returns:
            Formatted context string
        """
        documents = self.retrieve(query, top_k)
        
        if not documents:
            return "No relevant documents found."
        
        context_parts = []
        current_length = 0
        
        for i, doc in enumerate(documents):
            # Format document with source information
            source = doc.metadata.get('source', 'unknown')
            filename = doc.metadata.get('filename', 'unknown')
            similarity = doc.metadata.get('similarity_score', 0.0)
            
            doc_header = f"\n--- Document {i+1} (Source: {filename}, Similarity: {similarity:.3f}) ---\n"
            doc_content = doc.page_content
            doc_footer = f"\n--- End Document {i+1} ---\n"
            
            doc_text = doc_header + doc_content + doc_footer
            
            # Check if adding this document would exceed max length
            if current_length + len(doc_text) > max_context_length:
                # Try to add partial content
                remaining_space = max_context_length - current_length - len(doc_header) - len(doc_footer) - 50
                if remaining_space > 100:  # Only add if there's meaningful space
                    partial_content = doc_content[:remaining_space] + "..."
                    doc_text = doc_header + partial_content + doc_footer
                    context_parts.append(doc_text)
                break
            
            context_parts.append(doc_text)
            current_length += len(doc_text)
        
        return "\n".join(context_parts)
    
    def search_by_file_type(self, query: str, file_type: str, top_k: int = 5) -> List[Document]:
        """
        Retrieve documents filtered by file type.
        
        Args:
            query: Query string
            file_type: File extension to filter by (e.g., '.py', '.md')
            top_k: Number of documents to retrieve
            
        Returns:
            List of relevant Document objects of the specified type
        """
        # Get all documents first
        all_documents = self.retrieve(query, top_k * 2)  # Get more to filter
        
        # Filter by file type
        filtered_documents = []
        for doc in all_documents:
            if doc.metadata.get('file_type', '').lower() == file_type.lower():
                filtered_documents.append(doc)
                if len(filtered_documents) >= top_k:
                    break
        
        return filtered_documents
    
    def get_retrieval_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the retrieval system.
        
        Returns:
            Dictionary with retrieval system statistics
        """
        collection_info = self.vector_store.get_collection_info()
        embedding_dimension = self.embedder.get_embedding_dimension()
        
        return {
            'vector_store_info': collection_info,
            'embedding_dimension': embedding_dimension,
            'embedding_model': self.embedder.model_name
        } 