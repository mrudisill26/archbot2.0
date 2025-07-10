"""Helper utility functions for the RAG project."""

import os
from pathlib import Path
from typing import Dict, Any, List


def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format."""
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024.0 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"


def create_directory_structure(base_path: str, directories: List[str]) -> bool:
    """Create directory structure if it doesn't exist."""
    try:
        base = Path(base_path)
        for directory in directories:
            dir_path = base / directory
            dir_path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error creating directories: {e}")
        return False 