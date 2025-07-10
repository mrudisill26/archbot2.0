"""Configuration settings for the RAG project."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings and configuration."""
    
    def __init__(self):
        """Initialize settings from environment variables."""
        # API Configuration
        self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # Database Configuration
        self.chroma_db_path: str = os.getenv("CHROMA_DB_PATH", "./vectordb")
        self.repository_path: str = os.getenv("REPOSITORY_PATH", "./data/raw")
        
        # Text Processing Configuration
        self.chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
        self.chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))
        
        # Retrieval Configuration
        self.top_k_retrieval: int = int(os.getenv("TOP_K_RETRIEVAL", "5"))
        
        # LLM Configuration
        self.temperature: float = float(os.getenv("TEMPERATURE", "0.1"))
        self.max_tokens: int = int(os.getenv("MAX_TOKENS", "2048"))
        
        # Logging Configuration
        self.log_level: str = os.getenv("LOG_LEVEL", "INFO")
        
        # Create necessary directories
        self._create_directories()
    
    def _create_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        directories = [
            self.chroma_db_path,
            self.repository_path,
            "./data/processed",
            "./logs"
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    @property
    def supported_file_types(self) -> list[str]:
        """Return list of supported file types."""
        return [
            ".py", ".md", ".txt", ".json", ".yaml", ".yml", 
            ".js", ".ts", ".jsx", ".tsx", ".adoc"
        ]
    
    def validate(self) -> bool:
        """Validate configuration settings."""
        if not self.gemini_api_key:
            print("Error: GEMINI_API_KEY is required")
            return False
        
        if self.chunk_size <= 0:
            print("Error: CHUNK_SIZE must be positive")
            return False
        
        if self.chunk_overlap < 0:
            print("Error: CHUNK_OVERLAP must be non-negative")
            return False
        
        if self.top_k_retrieval <= 0:
            print("Error: TOP_K_RETRIEVAL must be positive")
            return False
        
        return True
    
    def __str__(self) -> str:
        """String representation of settings (without sensitive data)."""
        return f"""
RAG Project Settings:
- Repository Path: {self.repository_path}
- Vector DB Path: {self.chroma_db_path}
- Chunk Size: {self.chunk_size}
- Chunk Overlap: {self.chunk_overlap}
- Top K Retrieval: {self.top_k_retrieval}
- Temperature: {self.temperature}
- Max Tokens: {self.max_tokens}
- Log Level: {self.log_level}
- Supported File Types: {', '.join(self.supported_file_types)}
""" 