"""
RAG System Implementation
Handles question answering using LangChain and ChromaDB
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from typing import Dict, List, Optional
import os


class RAGSystem:
    """Retrieval-Augmented Generation system for financial documents"""
    
    def __init__(self, vectorstore_manager, model_name: str = "gemini-pro", temperature: float = 0):
        """
        Initialize RAG system
        
        Args:
            vectorstore_manager: VectorStoreManager instance
            model_name: Gemini model to use (gemini-pro or gemini-1.5-pro)
            temperature: Temperature for response generation
        """
        self.vectorstore_manager = vectorstore_manager
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        
        # Custom prompt template for financial documents
        self.prompt_template = """You are a financial analyst AI assistant. Use the following pieces of context from financial documents to answer the question at the end. 

If you don't know the answer based on the context provided, say so. Don't make up information.

When answering:
- Be precise and cite specific numbers when available
- Reference the source document when possible
- Provide context for financial metrics
- If the question requires calculations, show your work

Context:
{context}

Question: {question}

Answer:"""
        
        self.PROMPT = PromptTemplate(
            template=self.prompt_template,
            input_variables=["context", "question"]
        )
        
        self.qa_chain = None
    
    def initialize_qa_chain(self, search_kwargs: Optional[dict] = None):
        """
        Initialize the QA chain with retriever
        
        Args:
            search_kwargs: Parameters for retrieval (e.g., {"k": 4})
        """
        if search_kwargs is None:
            search_kwargs = {"k": 4}
        
        retriever = self.vectorstore_manager.get_retriever(search_kwargs=search_kwargs)
        
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.PROMPT}
        )
    
    def query(self, question: str) -> Dict:
        """
        Query the RAG system
        
        Args:
            question: User's question
            
        Returns:
            Dictionary with answer and source documents
        """
        if self.qa_chain is None:
            raise ValueError("QA chain not initialized. Call initialize_qa_chain first.")
        
        try:
            result = self.qa_chain({"query": question})
            
            return {
                "answer": result["result"],
                "source_documents": result["source_documents"],
                "success": True
            }
        except Exception as e:
            return {
                "answer": f"Error processing query: {str(e)}",
                "source_documents": [],
                "success": False
            }
    
    def query_with_sources(self, question: str) -> Dict:
        """
        Query and format response with source information
        
        Args:
            question: User's question
            
        Returns:
            Dictionary with formatted answer and sources
        """
        result = self.query(question)
        
        if not result["success"]:
            return result
        
        # Format source information
        sources = []
        for i, doc in enumerate(result["source_documents"], 1):
            source_info = {
                "index": i,
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "metadata": doc.metadata
            }
            sources.append(source_info)
        
        return {
            "answer": result["answer"],
            "sources": sources,
            "success": True
        }
    
    def batch_query(self, questions: List[str]) -> List[Dict]:
        """
        Process multiple queries
        
        Args:
            questions: List of questions
            
        Returns:
            List of result dictionaries
        """
        results = []
        for question in questions:
            result = self.query_with_sources(question)
            results.append({
                "question": question,
                "result": result
            })
        return results
    
    def get_relevant_context(self, query: str, k: int = 4) -> List[Dict]:
        """
        Get relevant context without generating an answer
        
        Args:
            query: Search query
            k: Number of documents to retrieve
            
        Returns:
            List of relevant document dictionaries
        """
        docs = self.vectorstore_manager.similarity_search(query, k=k)
        
        context = []
        for i, doc in enumerate(docs, 1):
            context.append({
                "index": i,
                "content": doc.page_content,
                "metadata": doc.metadata
            })
        
        return context
    
    def update_model(self, model_name: str, temperature: float = 0):
        """
        Update the language model
        
        Args:
            model_name: New Gemini model name
            temperature: New temperature setting
        """
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        # Reinitialize chain with new model
        if self.qa_chain is not None:
            self.initialize_qa_chain()
