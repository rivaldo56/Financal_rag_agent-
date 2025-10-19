"""
Document Processing Module
Handles PDF loading, text extraction, and chunking
"""

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List
import os
import shutil
from pathlib import Path


class DocumentProcessor:
    """Processes financial documents for RAG system"""
    
    def __init__(self, upload_dir: str = "./uploads"):
        """
        Initialize document processor
        
        Args:
            upload_dir: Directory to store uploaded files
        """
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)
        
        # Text splitter for chunking documents
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        Save uploaded file to disk
        
        Args:
            file_content: File content as bytes
            filename: Name of the file
            
        Returns:
            Full path to saved file
        """
        filepath = os.path.join(self.upload_dir, filename)
        
        with open(filepath, 'wb') as f:
            f.write(file_content)
        
        return filepath
    
    def load_pdf(self, filepath: str) -> List:
        """
        Load a PDF document
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            List of LangChain Document objects
        """
        try:
            loader = PyPDFLoader(filepath)
            documents = loader.load()
            return documents
        except Exception as e:
            raise Exception(f"Error loading PDF: {str(e)}")
    
    def split_documents(self, documents: List) -> List:
        """
        Split documents into smaller chunks
        
        Args:
            documents: List of LangChain Document objects
            
        Returns:
            List of chunked Document objects
        """
        try:
            chunks = self.text_splitter.split_documents(documents)
            return chunks
        except Exception as e:
            raise Exception(f"Error splitting documents: {str(e)}")
    
    def process_pdf(self, filepath: str) -> List:
        """
        Complete processing pipeline: load and split PDF
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            List of chunked Document objects
        """
        documents = self.load_pdf(filepath)
        chunks = self.split_documents(documents)
        return chunks
    
    def process_multiple_pdfs(self, filepaths: List[str]) -> List:
        """
        Process multiple PDF files
        
        Args:
            filepaths: List of paths to PDF files
            
        Returns:
            Combined list of chunked Document objects
        """
        all_chunks = []
        
        for filepath in filepaths:
            try:
                chunks = self.process_pdf(filepath)
                all_chunks.extend(chunks)
                print(f"Processed {filepath}: {len(chunks)} chunks")
            except Exception as e:
                print(f"Error processing {filepath}: {str(e)}")
        
        return all_chunks
    
    def get_uploaded_files(self) -> List[str]:
        """
        Get list of uploaded files
        
        Returns:
            List of filenames in upload directory
        """
        files = []
        for filename in os.listdir(self.upload_dir):
            if filename.endswith('.pdf'):
                files.append(filename)
        return files
    
    def delete_file(self, filename: str) -> bool:
        """
        Delete an uploaded file
        
        Args:
            filename: Name of file to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            filepath = os.path.join(self.upload_dir, filename)
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
            return False
        except Exception as e:
            print(f"Error deleting file: {str(e)}")
            return False
    
    def clear_uploads(self):
        """Clear all uploaded files"""
        try:
            shutil.rmtree(self.upload_dir)
            os.makedirs(self.upload_dir, exist_ok=True)
            print("Upload directory cleared.")
        except Exception as e:
            print(f"Error clearing uploads: {str(e)}")
    
    def get_document_stats(self, documents: List) -> dict:
        """
        Get statistics about processed documents
        
        Args:
            documents: List of Document objects
            
        Returns:
            Dictionary with document statistics
        """
        total_chars = sum(len(doc.page_content) for doc in documents)
        
        return {
            "total_chunks": len(documents),
            "total_characters": total_chars,
            "avg_chunk_size": total_chars // len(documents) if documents else 0,
            "sources": list(set(doc.metadata.get('source', 'unknown') for doc in documents))
        }
