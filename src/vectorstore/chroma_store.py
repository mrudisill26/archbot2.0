"""ChromaDB vector store implementation."""

import os
import uuid
from typing import List, Dict, Any, Optional, Tuple
import chromadb
from chromadb.config import Settings
from langchain_core.documents import Document


class ChromaStore:
    """ChromaDB vector store for document embeddings."""
    
    def __init__(self, db_path: str, collection_name: str = "repository_embeddings"):
        """
        Initialize the ChromaDB store.
        
        Args:
            db_path: Path to the ChromaDB database directory
            collection_name: Name of the collection to use
        """
        self.db_path = db_path
        self.collection_name = collection_name
        
        # Create database directory if it doesn't exist
        os.makedirs(db_path, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Repository document embeddings"}
        )
        
        print(f"Initialized ChromaDB at {db_path}")
    
    def add_documents(self, documents: List[Document]) -> bool:
        """
        Add documents with embeddings to the vector store.
        
        Args:
            documents: List of documents with embeddings in metadata
            
        Returns:
            True if successful, False otherwise
        """
        try:
            ids = []
            embeddings = []
            metadatas = []
            documents_content = []
            
            for doc in documents:
                # Check if document has embedding
                if 'embedding' not in doc.metadata:
                    print(f"Skipping document without embedding: {doc.metadata.get('source', 'unknown')}")
                    continue
                
                # Generate unique ID for the document
                doc_id = str(uuid.uuid4())
                
                # Prepare data for ChromaDB
                ids.append(doc_id)
                embeddings.append(doc.metadata['embedding'])
                
                # Prepare metadata (remove embedding to save space)
                metadata = doc.metadata.copy()
                del metadata['embedding']  # Remove embedding from metadata to save space
                metadatas.append(metadata)
                
                documents_content.append(doc.page_content)
            
            if not ids:
                print("No documents with embeddings to add")
                return False
            
            # Add to ChromaDB collection
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents_content
            )
            
            print(f"Added {len(ids)} documents to ChromaDB collection '{self.collection_name}'")
            return True
            
        except Exception as e:
            print(f"Error adding documents to ChromaDB: {str(e)}")
            return False
    
    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents using embedding.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            
        Returns:
            List of search results with documents and metadata
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            search_results = []
            if results and results.get('ids') and len(results['ids']) > 0:
                for i in range(len(results['ids'][0])):
                    result = {
                        'id': results['ids'][0][i],
                        'document': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i],
                        'similarity': 1 - results['distances'][0][i]  # Convert distance to similarity
                    }
                    search_results.append(result)
            
            return search_results
            
        except Exception as e:
            print(f"Error searching ChromaDB: {str(e)}")
            return []

    def search_with_metadata_filter(self, query_embedding: List[float], 
                                   metadata_filter: Dict[str, Any], 
                                   top_k: int = 20) -> List[Dict[str, Any]]:
        """
        Search for similar documents using embedding with metadata filtering.
        
        Args:
            query_embedding: Query embedding vector
            metadata_filter: Dictionary of metadata filters (e.g., {'product_type': 'Demo'})
            top_k: Number of results to return
            
        Returns:
            List of search results with documents and metadata
        """
        try:
            # Build ChromaDB where clause from metadata filter
            if len(metadata_filter) == 1:
                # Single filter
                key, value = next(iter(metadata_filter.items()))
                if isinstance(value, str):
                    where_clause = {key: {"$eq": value}}
                else:
                    where_clause = {key: value}
            else:
                # Multiple filters - use $and operator
                conditions = []
                for key, value in metadata_filter.items():
                    if isinstance(value, str):
                        conditions.append({key: {"$eq": value}})
                    else:
                        conditions.append({key: value})
                where_clause = {"$and": conditions}
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                where=where_clause,
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            search_results = []
            if results and results.get('ids') and len(results['ids']) > 0:
                for i in range(len(results['ids'][0])):
                    result = {
                        'id': results['ids'][0][i],
                        'document': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i],
                        'similarity': 1 - results['distances'][0][i]
                    }
                    search_results.append(result)
            
            print(f"Found {len(search_results)} documents matching metadata filter: {metadata_filter}")
            return search_results
            
        except Exception as e:
            print(f"Error searching ChromaDB with metadata filter: {str(e)}")
            return []

    def get_documents_by_metadata(self, metadata_filter: Dict[str, Any], 
                                 limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get documents that match specific metadata criteria without similarity search.
        
        Args:
            metadata_filter: Dictionary of metadata filters
            limit: Maximum number of results to return
            
        Returns:
            List of documents matching the metadata filter
        """
        try:
            # Build where clause
            if len(metadata_filter) == 1:
                # Single filter
                key, value = next(iter(metadata_filter.items()))
                if isinstance(value, str):
                    where_clause = {key: {"$eq": value}}
                else:
                    where_clause = {key: value}
            else:
                # Multiple filters - use $and operator
                conditions = []
                for key, value in metadata_filter.items():
                    if isinstance(value, str):
                        conditions.append({key: {"$eq": value}})
                    else:
                        conditions.append({key: value})
                where_clause = {"$and": conditions}
            
            results = self.collection.get(
                where=where_clause,
                limit=limit,
                include=["documents", "metadatas"]
            )
            
            documents = []
            for i in range(len(results['ids'])):
                doc = {
                    'id': results['ids'][i],
                    'document': results['documents'][i],
                    'metadata': results['metadatas'][i]
                }
                documents.append(doc)
            
            print(f"Found {len(documents)} documents matching metadata filter: {metadata_filter}")
            return documents
            
        except Exception as e:
            print(f"Error getting documents by metadata: {str(e)}")
            return []
    
    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection.
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            count = self.collection.count()
            return {
                'collection_name': self.collection_name,
                'document_count': count,
                'db_path': self.db_path
            }
        except Exception as e:
            print(f"Error getting collection info: {str(e)}")
            return {}
    
    def delete_collection(self) -> bool:
        """
        Delete the entire collection.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.client.delete_collection(name=self.collection_name)
            print(f"Deleted collection '{self.collection_name}'")
            return True
        except Exception as e:
            print(f"Error deleting collection: {str(e)}")
            return False
    
    def reset_collection(self) -> bool:
        """
        Reset the collection (delete and recreate).
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Delete existing collection
            try:
                self.client.delete_collection(name=self.collection_name)
            except:
                pass  # Collection might not exist
            
            # Create new collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Repository document embeddings"}
            )
            
            print(f"Reset collection '{self.collection_name}'")
            return True
        except Exception as e:
            print(f"Error resetting collection: {str(e)}")
            return False
    
    def get_documents_by_source(self, source_path: str) -> List[Dict[str, Any]]:
        """
        Get all documents from a specific source file.
        
        Args:
            source_path: Path to the source file
            
        Returns:
            List of documents from the specified source
        """
        try:
            results = self.collection.get(
                where={"source": source_path},
                include=["documents", "metadatas"]
            )
            
            documents = []
            for i in range(len(results['ids'])):
                doc = {
                    'id': results['ids'][i],
                    'document': results['documents'][i],
                    'metadata': results['metadatas'][i]
                }
                documents.append(doc)
            
            return documents
            
        except Exception as e:
            print(f"Error getting documents by source: {str(e)}")
            return [] 