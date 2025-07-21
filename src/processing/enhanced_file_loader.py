"""Enhanced file loading utility that extracts metadata from architecture documents."""

import os
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from langchain_core.documents import Document


class EnhancedFileLoader:
    """Enhanced file loader that extracts structured metadata from architecture documents."""
    
    def __init__(self, supported_extensions: List[str]):
        """
        Initialize the enhanced file loader.
        
        Args:
            supported_extensions: List of supported file extensions (e.g., ['.adoc', '.md'])
        """
        self.supported_extensions = supported_extensions
    
    def load_file(self, file_path: Path) -> Optional[Document]:
        """
        Load a single file and return a Document object with enhanced metadata.
        
        Args:
            file_path: Path to the file to load
            
        Returns:
            Document object with extracted metadata or None if file can't be loaded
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
            
            # Extract enhanced metadata from content
            metadata = self._extract_enhanced_metadata(file_path, content)
            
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
            List of Document objects with enhanced metadata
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
        
        # Show enhanced metadata extraction results
        self._show_metadata_summary(documents)
        
        return documents
    
    def _extract_enhanced_metadata(self, file_path: Path, content: str) -> Dict[str, Any]:
        """
        Extract enhanced metadata from file content, including structured MetaData section.
        
        Args:
            file_path: Path to the file
            content: File content
            
        Returns:
            Dictionary containing enhanced file metadata
        """
        # Get basic file metadata
        stat = file_path.stat()
        
        metadata = {
            'source': str(file_path),
            'filename': file_path.name,
            'file_type': file_path.suffix.lower(),
            'file_size': stat.st_size,
            'created_time': datetime.fromtimestamp(stat.st_ctime).isoformat(),
            'modified_time': datetime.fromtimestamp(stat.st_mtime).isoformat(),
            'relative_path': str(file_path.relative_to(file_path.parent.parent))
        }
        
        # Extract structured metadata from content
        structured_metadata = self._parse_structured_metadata(content)
        
        # Merge structured metadata with file metadata
        metadata.update(structured_metadata)
        
        # Determine asset type (demo vs architecture)
        metadata['asset_type'] = self._determine_asset_type(
            file_path.name, 
            structured_metadata.get('product_type', ''),
            content
        )
        
        # Use real title if available, otherwise use filename
        if 'title' in structured_metadata:
            metadata['display_title'] = structured_metadata['title']
        else:
            metadata['display_title'] = file_path.stem.replace('-', ' ').title()
        
        return metadata
    
    def _parse_structured_metadata(self, content: str) -> Dict[str, Any]:
        """
        Parse the structured MetaData section from the document content.
        
        Args:
            content: File content
            
        Returns:
            Dictionary of extracted structured metadata
        """
        structured_metadata = {}
        
        # First, look for URL field at the top of the file (before MetaData section)
        url_pattern = r':url @(.+?)(?=\n|$)'
        url_match = re.search(url_pattern, content, re.IGNORECASE)
        if url_match:
            url = url_match.group(1).strip()
            if url:
                structured_metadata['url'] = url
        
        # Look for MetaData section
        metadata_pattern = r'MetaData:\s*\n(.*?)(?=\n\n|\n==|\n_|\nSome|\Z)'
        metadata_match = re.search(metadata_pattern, content, re.DOTALL | re.IGNORECASE)
        
        if metadata_match:
            metadata_section = metadata_match.group(1)
            
            # Parse line by line for more accurate extraction
            lines = metadata_section.split('\n')
            
            # Define field mappings (case-insensitive)
            field_mappings = {
                'name': 'title',
                'summary': 'summary',
                'metadesc': 'description', 
                'keywords': 'keywords',
                'vertical': 'vertical',
                'solution': 'solution',
                'platform': 'platform',
                'product': 'product',
                'producttype': 'product_type',
                'reference-only': 'reference_only'
            }
            
            for line in lines:
                line = line.strip()
                if ':' in line:
                    # Split on first colon only
                    key_part, value_part = line.split(':', 1)
                    key = key_part.strip().lower()
                    value = value_part.strip()
                    
                    # Map to our field names
                    if key in field_mappings:
                        field_name = field_mappings[key]
                        if field_name == 'reference_only':
                            structured_metadata[field_name] = value.lower() in ['true', 'yes', '1']
                        else:
                            structured_metadata[field_name] = value
        
        return structured_metadata
    
    def _determine_asset_type(self, filename: str, product_type: str, content: str) -> str:
        """
        Determine asset type based on multiple indicators.
        
        Args:
            filename: File name
            product_type: Product type from metadata
            content: File content
            
        Returns:
            Asset type: 'demo' or 'architecture'
        """
        # Check product type field first (most reliable)
        product_type_lower = product_type.lower()
        if 'demo' in product_type_lower:
            return 'demo'
        elif 'architecture' in product_type_lower or 'portfolio architecture' in product_type_lower:
            return 'architecture'
        
        # Check filename
        if 'demo' in filename.lower():
            return 'demo'
        
        # Check content for demo indicators
        demo_indicators = [
            'demo', 'walkthrough', 'step-by-step', 'hands-on',
            'tutorial', 'guide', 'interactive', 'try it'
        ]
        
        content_lower = content.lower()
        demo_score = sum(1 for indicator in demo_indicators if indicator in content_lower)
        
        # If we find multiple demo indicators, classify as demo
        if demo_score >= 2:
            return 'demo'
        
        return 'architecture'
    
    def _show_metadata_summary(self, documents: List[Document]):
        """Show summary of extracted metadata."""
        if not documents:
            return
        
        print(f"\n📊 Enhanced Metadata Extraction Summary:")
        print("-" * 50)
        
        # Count asset types
        demo_count = sum(1 for doc in documents if doc.metadata.get('asset_type') == 'demo')
        arch_count = len(documents) - demo_count
        
        # Count reference-only documents
        ref_only_count = sum(1 for doc in documents if doc.metadata.get('reference_only', False))
        
        print(f"🚀 Demo assets: {demo_count}")
        print(f"🏗️ Architecture assets: {arch_count}")
        print(f"📚 Reference-only documents: {ref_only_count}")
        
        # Show sample titles (real vs filename)
        print(f"\n📝 Sample Real Titles Extracted:")
        for doc in documents[:5]:
            filename = doc.metadata.get('filename', 'unknown')
            real_title = doc.metadata.get('title', 'No title found')
            display_title = doc.metadata.get('display_title', filename)
            asset_type = doc.metadata.get('asset_type', 'unknown')
            
            icon = "🚀" if asset_type == "demo" else "🏗️"
            print(f"  {icon} File: {filename}")
            print(f"     Real Title: {real_title}")
            if doc.metadata.get('summary'):
                print(f"     Summary: {doc.metadata.get('summary')[:100]}...")
            print()
        
        if len(documents) > 5:
            print(f"  ... and {len(documents) - 5} more documents")
        
        # Show metadata field coverage
        fields_found = {}
        for doc in documents:
            for field in ['title', 'summary', 'description', 'keywords', 'product']:
                if doc.metadata.get(field):
                    fields_found[field] = fields_found.get(field, 0) + 1
        
        print(f"\n📈 Metadata Field Coverage:")
        for field, count in fields_found.items():
            percentage = (count / len(documents)) * 100
            print(f"  {field}: {count}/{len(documents)} ({percentage:.1f}%)")
