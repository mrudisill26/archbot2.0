"""
Enhanced Create Vector Database - Architecture Assets Indexing with Real Titles

This enhanced script extracts real titles from MetaData sections and provides
better metadata extraction for architecture documents.

Usage:
    python Create_VectorDB_Enhanced.py [--source SOURCE_DIR] [--output OUTPUT_DIR]
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime
from typing import List

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import Settings
from src.processing.text_splitter import TextSplitter
from src.processing.embedder import Embedder
from src.vectorstore.chroma_store import ChromaStore
from langchain_core.documents import Document

# Import our enhanced file loader
sys.path.append(str(Path(__file__).parent.parent / "src" / "processing"))
from enhanced_file_loader import EnhancedFileLoader

# ============================================================================
# CONFIGURATION SECTION
# ============================================================================

# Default paths
DEFAULT_SOURCE_PATH = './data/raw/port'
DEFAULT_OUTPUT_PATH = './vectordb'
SUPPORTED_EXTENSIONS = ['.adoc', '.md']

# ============================================================================
# ENHANCED HELPER FUNCTIONS
# ============================================================================

def check_arch_directory(repo_path: str) -> bool:
    """Check if architecture repository exists and has .adoc/.md files."""
    arch_dir = Path(repo_path)
    
    if not arch_dir.exists():
        print(f"❌ Architecture repository not found at {arch_dir}")
        print("Please ensure the repository path is correct.")
        return False
    
    # Get list of supported files
    files = []
    for ext in SUPPORTED_EXTENSIONS:
        files.extend(list(arch_dir.glob(f"**/*{ext}")))
    
    if not files:
        print(f"❌ No supported files found in {arch_dir}")
        print(f"Supported file types: {', '.join(SUPPORTED_EXTENSIONS)}")
        return False
    
    print(f"✅ Found {len(files)} supported files in {arch_dir}")
    return True

def create_timestamped_collection_name() -> str:
    """Generate a timestamped collection name for the vector database."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"architecture_assets_{timestamp}"

def create_timestamped_db_path(output_dir: str) -> str:
    """Create a timestamped database path."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    db_name = f"arch_vectordb_{timestamp}"
    return os.path.join(output_dir, db_name)

def save_enhanced_db_info(db_path: str, collection_name: str, source_path: str, 
                         output_dir: str, documents: List[Document]):
    """Save enhanced database information to a metadata file."""
    info_file = os.path.join(output_dir, f"{Path(db_path).name}_info.txt")
    
    # Count asset types
    demo_count = sum(1 for doc in documents if doc.metadata.get('asset_type') == 'demo')
    arch_count = len(documents) - demo_count
    
    # Count metadata coverage
    titles_found = sum(1 for doc in documents if doc.metadata.get('title'))
    summaries_found = sum(1 for doc in documents if doc.metadata.get('summary'))
    
    with open(info_file, 'w') as f:
        f.write(f"Enhanced Architecture Vector Database Info\n")
        f.write(f"=========================================\n\n")
        f.write(f"Created: {datetime.now().isoformat()}\n")
        f.write(f"Source Directory: {source_path}\n")
        f.write(f"Database Path: {db_path}\n")
        f.write(f"Collection Name: {collection_name}\n")
        f.write(f"Total Documents: {len(documents)}\n")
        f.write(f"Demo Assets: {demo_count}\n")
        f.write(f"Architecture Assets: {arch_count}\n")
        f.write(f"Real Titles Extracted: {titles_found}\n")
        f.write(f"Summaries Extracted: {summaries_found}\n")
        f.write(f"Supported Extensions: {', '.join(SUPPORTED_EXTENSIONS)}\n\n")
        
        f.write(f"Sample Extracted Titles:\n")
        f.write(f"========================\n")
        for doc in documents[:10]:
            filename = doc.metadata.get('filename', 'unknown')
            title = doc.metadata.get('title', 'No title found')
            asset_type = doc.metadata.get('asset_type', 'unknown')
            f.write(f"File: {filename}\n")
            f.write(f"Title: {title}\n")  
            f.write(f"Type: {asset_type}\n")
            f.write(f"---\n")
    
    print(f"📄 Enhanced database info saved to: {info_file}")

# ============================================================================
# MAIN ENHANCED VECTOR DATABASE CREATION FUNCTION
# ============================================================================

def create_enhanced_vector_database(source_path: str, output_path: str) -> tuple:
    """
    Create enhanced vector database with real titles and metadata extraction.
    
    Args:
        source_path: Path to source directory containing architecture files
        output_path: Path to output directory for vector database
        
    Returns:
        tuple: (success: bool, db_path: str, collection_name: str)
    """
    print("=== Enhanced Architecture Vector Database Creation ===\n")
    
    try:
        # 1. Load configuration
        print("1. Loading configuration...")
        settings = Settings()
        print(f"Configuration loaded successfully")
        print(f"Source directory: {source_path}")
        print(f"Output directory: {output_path}")
        
        # 2. Check source directory
        print("\n2. Validating source directory...")
        if not check_arch_directory(source_path):
            print(f"\n💡 Please ensure:")
            print(f"   1. Source directory exists: {source_path}")
            print(f"   2. Directory contains .adoc or .md files")
            return False, "", ""
        
        # 3. Create output directory
        os.makedirs(output_path, exist_ok=True)
        print(f"✅ Output directory ready: {output_path}")
        
        # 4. Create timestamped database path and collection name
        db_path = create_timestamped_db_path(output_path)
        collection_name = create_timestamped_collection_name()
        
        print(f"\n3. Initializing enhanced components...")
        print(f"Database path: {db_path}")
        print(f"Collection name: {collection_name}")
        
        # 5. Initialize enhanced processing components
        enhanced_file_loader = EnhancedFileLoader(SUPPORTED_EXTENSIONS)
        text_splitter = TextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        embedder = Embedder(settings.gemini_api_key)
        vector_store = ChromaStore(db_path, collection_name)
        
        print("All enhanced components initialized successfully!")
        
        # 6. Load documents with enhanced metadata extraction
        print(f"\n4. Loading documents with enhanced metadata extraction...")
        documents = enhanced_file_loader.load_directory(source_path)
        
        if not documents:
            print("❌ No documents could be loaded!")
            return False, db_path, collection_name
        
        # 7. Show enhanced loading statistics
        print(f"\n5. Enhanced metadata extraction completed!")
        
        # 8. Split documents into chunks (preserving enhanced metadata)
        print(f"\n6. Splitting documents into chunks...")
        chunks = text_splitter.split_documents(documents)
        stats = text_splitter.get_chunk_stats(chunks)
        print(f"Chunk statistics: {stats}")
        
        # Show sample chunk titles
        print(f"\n📋 Sample chunk titles:")
        for chunk in chunks[:5]:
            title = chunk.metadata.get('title', chunk.metadata.get('filename', 'Unknown'))
            display_title = chunk.metadata.get('display_title', title)
            asset_type = chunk.metadata.get('asset_type', 'unknown')
            icon = "🚀" if asset_type == "demo" else "🏗️"
            print(f"  {icon} {display_title}")
        
        # 9. Create embeddings
        print(f"\n7. Creating embeddings...")
        print("⏳ This may take a while depending on the number of documents...")
        embedded_chunks = embedder.embed_documents(chunks)
        
        if not embedded_chunks:
            print("❌ Failed to create embeddings!")
            return False, db_path, collection_name
        
        print(f"✅ Created embeddings for {len(embedded_chunks)} chunks")
        
        # 10. Store in vector database
        print(f"\n8. Storing in enhanced vector database...")
        success = vector_store.add_documents(embedded_chunks)
        
        if not success:
            print("❌ Failed to store documents in vector database!")
            return False, db_path, collection_name
        
        # 11. Display final enhanced statistics
        collection_info = vector_store.get_collection_info()
        print(f"\n✅ Enhanced vector database created successfully!")
        print(f"Database info: {collection_info}")
        
        # 12. Save enhanced metadata
        save_enhanced_db_info(db_path, collection_name, source_path, output_path, documents)
        
        print(f"\n🎉 Enhanced vector database creation completed!")
        print(f"📁 Database location: {db_path}")
        print(f"🏷️  Collection name: {collection_name}")
        print(f"📊 Total chunks indexed: {len(embedded_chunks)}")
        print(f"🎯 Real titles extracted and preserved!")
        
        return True, db_path, collection_name
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False, "", ""

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Create enhanced vector database with real titles from architecture assets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python Create_VectorDB_Enhanced.py
  python Create_VectorDB_Enhanced.py --source ./data/raw/port
  python Create_VectorDB_Enhanced.py --source ./data/raw/port --output ./vectordb
        """
    )
    
    parser.add_argument(
        '--source', '-s',
        type=str,
        default=DEFAULT_SOURCE_PATH,
        help=f'Source directory containing architecture files (default: {DEFAULT_SOURCE_PATH})'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=DEFAULT_OUTPUT_PATH,
        help=f'Output directory for vector database (default: {DEFAULT_OUTPUT_PATH})'
    )
    
    return parser.parse_args()

def main():
    """Main function for enhanced vector database creation."""
    args = parse_arguments()
    
    # Convert to absolute paths
    source_path = os.path.abspath(args.source)
    output_path = os.path.abspath(args.output)
    
    print(f"Enhanced Architecture Vector Database Creator")
    print(f"Source: {source_path}")
    print(f"Output: {output_path}")
    print("-" * 50)
    
    # Create enhanced vector database
    success, db_path, collection_name = create_enhanced_vector_database(source_path, output_path)
    
    if success:
        print(f"\n✅ SUCCESS!")
        print(f"Enhanced vector database ready with real titles!")
        print(f"Use this database path: {db_path}")
        print(f"Collection name: {collection_name}")
        print(f"\n🚀 Next step: Run the enhanced chatbot!")
        print(f"python examples/archbotenhanced.py")
    else:
        print(f"\n❌ FAILED!")
        print(f"Enhanced vector database creation was not successful.")
        sys.exit(1)

if __name__ == "__main__":
    main()
