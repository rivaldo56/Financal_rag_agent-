"""
ChromaDB Vector Store Integration
Manages document embeddings and similarity search
"""

import chromadb
from chromadb.config import Settings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from typing import List, Optional
import os


class VectorStoreManager:
    """Manages ChromaDB vector store for document embeddings"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize the vector store manager
        
        Args:
            persist_directory: Directory to persist ChromaDB data
        """
        self.persist_directory = persist_directory
        # Use HuggingFace embeddings (free, no API key required)
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.vectorstore = None
        
        # Create persist directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(path=persist_directory)
        
    def create_vectorstore(self, documents: List, collection_name: str = "financial_docs") -> Chroma:
        """
        Create a new vector store from documents
        
        Args:
            documents: List of LangChain documents
            collection_name: Name of the ChromaDB collection
            
        Returns:
            Chroma vector store instance
        """
        self.vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            persist_directory=self.persist_directory,
            collection_name=collection_name
        )
        return self.vectorstore
    
    def load_vectorstore(self, collection_name: str = "financial_docs") -> Optional[Chroma]:
        """
        Load an existing vector store
        
        Args:
            collection_name: Name of the ChromaDB collection
            
        Returns:
            Chroma vector store instance or None if not found
        """
        try:
            self.vectorstore = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
                collection_name=collection_name
            )
            return self.vectorstore
        except Exception as e:
            print(f"Error loading vector store: {e}")
            return None
    
    def add_documents(self, documents: List):
        """
        Add new documents to existing vector store
        
        Args:
            documents: List of LangChain documents
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized. Call create_vectorstore first.")
        
        self.vectorstore.add_documents(documents)
    
    def similarity_search(self, query: str, k: int = 4) -> List:
        """
        Perform similarity search
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of relevant documents
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized.")
        
        return self.vectorstore.similarity_search(query, k=k)
    
    def similarity_search_with_score(self, query: str, k: int = 4) -> List:
        """
        Perform similarity search with relevance scores
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of tuples (document, score)
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized.")
        
        return self.vectorstore.similarity_search_with_score(query, k=k)
    
    def get_retriever(self, search_kwargs: Optional[dict] = None):
        """
        Get a retriever for the vector store
        
        Args:
            search_kwargs: Additional search parameters
            
        Returns:
            Retriever instance
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized.")
        
        if search_kwargs is None:
            search_kwargs = {"k": 4}
        
        return self.vectorstore.as_retriever(search_kwargs=search_kwargs)
    
    def delete_collection(self, collection_name: str = "financial_docs"):
        """
        Delete a collection from the vector store
        
        Args:
            collection_name: Name of the collection to delete
        """
        try:
            self.client.delete_collection(name=collection_name)
            self.vectorstore = None
            print(f"Collection '{collection_name}' deleted successfully.")
        except Exception as e:
            print(f"Error deleting collection: {e}")
    
    def get_collection_stats(self, collection_name: str = "financial_docs") -> dict:
        """
        Get statistics about a collection
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            Dictionary with collection statistics
        """
        try:
            collection = self.client.get_collection(name=collection_name)
            count = collection.count()
            return {
                "collection_name": collection_name,
                "document_count": count
            }
        except Exception as e:
            return {
                "collection_name": collection_name,
                "document_count": 0,
                "error": str(e)
            }
