"""
Script to ingest documents and build vector index
Run: python -m backend.scripts.ingest
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.rag.ingestion import ingestion
from backend.rag.retriever import retriever
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    """Ingest documents and build index"""
    logger.info("Starting document ingestion...")
    
    # Process documents
    documents = ingestion.process_documents("backend/data/raw")
    
    if not documents:
        logger.error("No documents found to process")
        return
    
    logger.info(f"Processed {len(documents)} document chunks")
    
    # Build index
    logger.info("Building FAISS index...")
    retriever.build_index(documents)
    
    logger.info("✓ Ingestion complete!")


if __name__ == "__main__":
    main()
