from typing import List, Tuple
import pickle
from pathlib import Path
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
from ..utils.config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class HybridRetriever:
    """Semantic retrieval with similarity threshold"""
    
    def __init__(self):
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=settings.embedding_model,
            google_api_key=settings.google_api_key
        )
        self.vectorstore = None
        self.index_path = Path("backend/data/processed/faiss_index")
    
    def build_index(self, documents: List[Document]):
        """Build FAISS index from documents"""
        logger.info(f"Building index from {len(documents)} documents")
        
        self.vectorstore = FAISS.from_documents(
            documents,
            self.embeddings
        )
        
        # Save index
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.vectorstore.save_local(str(self.index_path))
        logger.info("Index saved successfully")
    
    def load_index(self):
        """Load existing FAISS index"""
        if not self.index_path.exists():
            raise FileNotFoundError("Index not found. Run ingestion first.")
        
        self.vectorstore = FAISS.load_local(
            str(self.index_path),
            self.embeddings
        )
        logger.info("Index loaded successfully")
    
    def retrieve(self, query: str) -> Tuple[List[Document], float]:
        """
        Retrieve relevant documents with similarity scores
        
        Returns:
            (documents, max_similarity_score)
        """
        if not self.vectorstore:
            self.load_index()
        
        # Get documents with scores
        docs_with_scores = self.vectorstore.similarity_search_with_score(
            query,
            k=settings.top_k_results
        )
        
        if not docs_with_scores:
            return [], 0.0
        
        # FAISS returns distance, convert to similarity (lower distance = higher similarity)
        # Normalize: similarity = 1 / (1 + distance)
        documents = []
        similarities = []
        
        for doc, distance in docs_with_scores:
            similarity = 1 / (1 + distance)
            # Store similarity in metadata for confidence calculation
            doc.metadata['similarity'] = similarity
            documents.append(doc)
            similarities.append(similarity)
            logger.debug(f"Retrieved doc with similarity: {similarity:.3f}")
        
        max_similarity = max(similarities) if similarities else 0.0
        
        return documents, max_similarity
    
    def is_in_domain(self, query: str) -> bool:
        """Check if query is within domain based on similarity threshold"""
        _, max_similarity = self.retrieve(query)
        
        is_valid = max_similarity >= settings.similarity_threshold
        logger.info(f"Domain check: similarity={max_similarity:.3f}, threshold={settings.similarity_threshold}, valid={is_valid}")
        
        return is_valid


retriever = HybridRetriever()
