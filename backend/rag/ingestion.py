from typing import List
from pathlib import Path
import pypdf
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from ..utils.config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class DocumentIngestion:
    """Process and chunk documents for RAG"""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def load_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        try:
            reader = pypdf.PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"PDF loading error: {e}")
            raise
    
    def load_text(self, file_path: str) -> str:
        """Load plain text file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def process_documents(self, data_dir: str) -> List[Document]:
        """
        Load and chunk all documents from directory
        
        Returns:
            List of Document objects with chunks
        """
        documents = []
        data_path = Path(data_dir)
        
        # Process all files
        for file_path in data_path.rglob('*'):
            if file_path.is_file():
                try:
                    if file_path.suffix == '.pdf':
                        text = self.load_pdf(str(file_path))
                    elif file_path.suffix in ['.txt', '.md']:
                        text = self.load_text(str(file_path))
                    else:
                        continue
                    
                    # Create chunks
                    chunks = self.text_splitter.create_documents(
                        [text],
                        metadatas=[{"source": str(file_path)}]
                    )
                    documents.extend(chunks)
                    logger.info(f"Processed {file_path}: {len(chunks)} chunks")
                    
                except Exception as e:
                    logger.error(f"Error processing {file_path}: {e}")
        
        logger.info(f"Total documents processed: {len(documents)}")
        return documents


ingestion = DocumentIngestion()
