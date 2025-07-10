"""File loading utility for repository files."""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from langchain_core.documents import Document


class FileLoader:
    """Loads files from a repository and creates Document objects."""
    
    def __init__(self, supported_extensions: List[str]):
        """
        Initialize the file loader.
        
        Args:
            supported_extensions: List of supported file extensions (e.g., ['.py', '.md'])
        """
        self.supported_extensions = supported_extensions
    
    def load_file(self, file_path: Path) -> Optional[Document]:
        """
        Load a single file and return a Document object.
        
        Args:
            file_path: Path to the file to load
            
        Returns:
            Document object or None if file can't be loaded
        """
        try:
            # Check if file extension is supported
            if file_path.suffix.lower() not in self.supported_extensions:
                return None
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Skip empty files
            if not content.strip():
                return None
            
            # Create metadata
            metadata = self._extract_metadata(file_path)
            
            # Create Document object
            document = Document(
                page_content=content,
                metadata=metadata
            )
            
            return document
            
        except Exception as e:
            print(f"Error loading file {file_path}: {str(e)}")
            return None
    
    def load_directory(self, directory_path: str) -> List[Document]:
        """
        Load all supported files from a directory recursively.
        
        Args:
            directory_path: Path to the directory to scan
            
        Returns:
            List of Document objects
        """
        documents = []
        directory = Path(directory_path)
        
        if not directory.exists():
            print(f"Directory {directory_path} does not exist")
            return documents
        
        # Walk through all files recursively
        for file_path in directory.rglob('*'):
            if file_path.is_file():
                document = self.load_file(file_path)
                if document:
                    documents.append(document)
        
        print(f"Loaded {len(documents)} documents from {directory_path}")
        return documents
    
    def _extract_metadata(self, file_path: Path) -> Dict[str, Any]:
        """
        Extract metadata from a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dictionary containing file metadata
        """
        stat = file_path.stat()
        
        return {
            'source': str(file_path),
            'filename': file_path.name,
            'file_type': file_path.suffix.lower(),
            'file_size': stat.st_size,
            'created_time': datetime.fromtimestamp(stat.st_ctime).isoformat(),
            'modified_time': datetime.fromtimestamp(stat.st_mtime).isoformat(),
            'relative_path': str(file_path.relative_to(file_path.parent.parent))
        }
    
    def get_supported_files(self, directory_path: str) -> List[Path]:
        """
        Get list of all supported files in a directory.
        
        Args:
            directory_path: Path to the directory to scan
            
        Returns:
            List of Path objects for supported files
        """
        supported_files = []
        directory = Path(directory_path)
        
        if not directory.exists():
            return supported_files
        
        for file_path in directory.rglob('*'):
            if (file_path.is_file() and 
                file_path.suffix.lower() in self.supported_extensions):
                supported_files.append(file_path)
        
        return supported_files 