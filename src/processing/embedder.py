"""Embedding utility using Google's Gemini API."""

import time
from typing import List, Optional
import google.generativeai as genai
from langchain_core.documents import Document


class Embedder:
    """Creates embeddings using Google's Gemini API."""
    
    def __init__(self, api_key: str, model_name: str = "models/text-embedding-004"):
        """
        Initialize the embedder.
        
        Args:
            api_key: Google Gemini API key
            model_name: Name of the embedding model to use
        """
        self.api_key = api_key
        self.model_name = model_name
        
        # Configure the API
        genai.configure(api_key=api_key)
        
        # Test API connection
        try:
            # Try to list models to verify API key works
            models = list(genai.list_models())
            print(f"Connected to Gemini API. Available models: {len(models)}")
        except Exception as e:
            raise ValueError(f"Failed to connect to Gemini API: {str(e)}")
    
    def embed_text(self, text: str, title: str = "") -> Optional[List[float]]:
        """
        Create embedding for a single text.
        
        Args:
            text: Text to embed
            title: Optional title for the text (can improve embedding quality)
            
        Returns:
            List of floats representing the embedding, or None if failed
        """
        try:
            # Use the embed_content method
            result = genai.embed_content(
                model=self.model_name,
                content=text,
                title=title,
                task_type="retrieval_document"
            )
            
            return result['embedding']
            
        except Exception as e:
            print(f"Error creating embedding: {str(e)}")
            return None
    
    def embed_documents(self, documents: List[Document], batch_size: int = 100) -> List[Document]:
        """
        Create embeddings for multiple documents.
        
        Args:
            documents: List of documents to embed
            batch_size: Number of documents to process at once
            
        Returns:
            List of documents with embeddings added to metadata
        """
        embedded_docs = []
        
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            print(f"Processing batch {i//batch_size + 1}/{(len(documents)-1)//batch_size + 1} ({len(batch)} documents)")
            
            for doc in batch:
                # Create title from filename or source
                title = doc.metadata.get('filename', doc.metadata.get('source', ''))
                
                # Get embedding
                embedding = self.embed_text(doc.page_content, title)
                
                if embedding:
                    # Add embedding to document metadata
                    doc.metadata['embedding'] = embedding
                    doc.metadata['embedding_model'] = self.model_name
                    doc.metadata['embedding_created'] = time.time()
                    embedded_docs.append(doc)
                else:
                    print(f"Failed to embed document: {doc.metadata.get('source', 'unknown')}")
                
                # Add a small delay to respect rate limits
                time.sleep(0.1)
        
        print(f"Successfully embedded {len(embedded_docs)} out of {len(documents)} documents")
        return embedded_docs
    
    def embed_query(self, query: str) -> Optional[List[float]]:
        """
        Create embedding for a query text.
        
        Args:
            query: Query text to embed
            
        Returns:
            List of floats representing the embedding, or None if failed
        """
        try:
            result = genai.embed_content(
                model=self.model_name,
                content=query,
                task_type="retrieval_query"
            )
            
            return result['embedding']
            
        except Exception as e:
            print(f"Error creating query embedding: {str(e)}")
            return None
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings produced by the model.
        
        Returns:
            Dimension of the embedding vectors
        """
        # For text-embedding-004, the dimension is 768
        if "text-embedding-004" in self.model_name:
            return 768
        else:
            # Try to get dimension by embedding a test string
            test_embedding = self.embed_text("test")
            return len(test_embedding) if test_embedding else 768 