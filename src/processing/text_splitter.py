"""Text splitting utility for chunking documents."""

from typing import List, Dict, Any
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


class TextSplitter:
    """Splits documents into smaller chunks for embedding."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize the text splitter.
        
        Args:
            chunk_size: Maximum size of each chunk in characters
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Create splitter with appropriate separators for code and text
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=[
                "\n\n",      # Paragraph breaks
                "\n",        # Line breaks
                "\r\n",      # Windows line breaks
                "\r",        # Mac line breaks
                " ",         # Spaces
                "",          # Character level
            ],
            keep_separator=True
        )
    
    def split_document(self, document: Document) -> List[Document]:
        """
        Split a single document into chunks.
        
        Args:
            document: Document to split
            
        Returns:
            List of Document chunks
        """
        # Split the document content
        chunks = self.splitter.split_text(document.page_content)
        
        # Create Document objects for each chunk
        chunk_documents = []
        for i, chunk in enumerate(chunks):
            # Create metadata for the chunk
            chunk_metadata = document.metadata.copy()
            chunk_metadata.update({
                'chunk_index': i,
                'total_chunks': len(chunks),
                'chunk_size': len(chunk),
                'chunk_start': self._find_chunk_start(document.page_content, chunk, i),
                'is_chunk': True
            })
            
            chunk_doc = Document(
                page_content=chunk,
                metadata=chunk_metadata
            )
            chunk_documents.append(chunk_doc)
        
        return chunk_documents
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split multiple documents into chunks.
        
        Args:
            documents: List of documents to split
            
        Returns:
            List of all document chunks
        """
        all_chunks = []
        
        for doc in documents:
            chunks = self.split_document(doc)
            all_chunks.extend(chunks)
        
        print(f"Split {len(documents)} documents into {len(all_chunks)} chunks")
        return all_chunks
    
    def _find_chunk_start(self, full_text: str, chunk: str, chunk_index: int) -> int:
        """
        Find the starting position of a chunk in the full text.
        
        Args:
            full_text: The complete document text
            chunk: The chunk text
            chunk_index: Index of the chunk
            
        Returns:
            Starting position of the chunk in the full text
        """
        try:
            # For first chunk, start at 0
            if chunk_index == 0:
                return 0
            
            # Try to find the chunk in the full text
            start_pos = full_text.find(chunk.strip())
            return start_pos if start_pos != -1 else 0
        except:
            return 0
    
    def get_chunk_stats(self, chunks: List[Document]) -> Dict[str, Any]:
        """
        Get statistics about the chunks.
        
        Args:
            chunks: List of document chunks
            
        Returns:
            Dictionary with chunk statistics
        """
        if not chunks:
            return {}
        
        chunk_sizes = [len(chunk.page_content) for chunk in chunks]
        
        return {
            'total_chunks': len(chunks),
            'average_chunk_size': sum(chunk_sizes) / len(chunk_sizes),
            'min_chunk_size': min(chunk_sizes),
            'max_chunk_size': max(chunk_sizes),
            'total_characters': sum(chunk_sizes),
            'files_processed': len(set(chunk.metadata.get('source', '') for chunk in chunks))
        } 