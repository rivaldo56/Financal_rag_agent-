"""
CrewAI Agent Implementation
Multi-agent system for financial document analysis
"""

from crewai import Agent, Task, Crew, Process
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Dict, List, Optional
import os


class FinancialAnalysisCrewAI:
    """Multi-agent system for financial document analysis using CrewAI"""
    
    def __init__(self, rag_system, model_name: str = "gemini-pro"):
        """
        Initialize the CrewAI system
        
        Args:
            rag_system: RAGSystem instance for document retrieval
            model_name: Gemini model to use (gemini-pro or gemini-1.5-pro)
        """
        self.rag_system = rag_system
        self.llm = ChatGoogleGenerativeAI(
            model=model_name, 
            temperature=0.1,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        
        # Initialize agents
        self.document_retriever = self._create_retriever_agent()
        self.financial_analyst = self._create_analyst_agent()
        self.report_writer = self._create_writer_agent()
    
    def _create_retriever_agent(self) -> Agent:
        """Create document retrieval specialist agent"""
        return Agent(
            role="Document Retrieval Specialist",
            goal="Find and extract the most relevant information from financial documents",
            backstory="""You are an expert at searching through financial documents 
            and identifying relevant information. You excel at understanding financial 
            terminology and can quickly locate specific data points, metrics, and 
            contextual information from annual reports and financial statements.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def _create_analyst_agent(self) -> Agent:
        """Create financial analyst agent"""
        return Agent(
            role="Financial Analyst",
            goal="Analyze financial data and provide insights based on retrieved information",
            backstory="""You are a seasoned financial analyst with expertise in 
            corporate finance, accounting, and investment analysis. You can interpret 
            financial statements, identify trends, calculate key metrics, and provide 
            meaningful insights. You always base your analysis on facts and clearly 
            state when information is insufficient.""",
            verbose=True,
            allow_delegation=True,
            llm=self.llm
        )
    
    def _create_writer_agent(self) -> Agent:
        """Create report writer agent"""
        return Agent(
            role="Financial Report Writer",
            goal="Synthesize analysis into clear, concise, and well-structured responses",
            backstory="""You are an expert financial writer who specializes in 
            creating clear, accurate, and insightful reports. You can take complex 
            financial analysis and present it in an accessible way while maintaining 
            precision and professional standards.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def analyze_query(self, query: str, context: Optional[str] = None) -> Dict:
        """
        Analyze a financial query using the multi-agent system
        
        Args:
            query: User's financial query
            context: Optional additional context
            
        Returns:
            Dictionary with analysis results
        """
        # Retrieve relevant documents
        rag_result = self.rag_system.query_with_sources(query)
        
        if not rag_result["success"]:
            return {
                "answer": rag_result["answer"],
                "success": False
            }
        
        # Build context from retrieved documents
        retrieved_context = "\n\n".join([
            f"Source {src['index']}: {src['content']}"
            for src in rag_result["sources"]
        ])
        
        # Create tasks for agents
        retrieval_task = Task(
            description=f"""Review the following retrieved information and identify 
            the most relevant pieces that answer this query: {query}
            
            Retrieved Information:
            {retrieved_context}
            
            Provide a summary of the key relevant information.""",
            agent=self.document_retriever,
            expected_output="Summary of relevant information from the documents"
        )
        
        analysis_task = Task(
            description=f"""Based on the retrieved information, provide a detailed 
            financial analysis to answer: {query}
            
            - Calculate any relevant metrics if needed
            - Identify trends or patterns
            - Provide context and interpretation
            - Note any limitations or missing information""",
            agent=self.financial_analyst,
            expected_output="Detailed financial analysis with insights"
        )
        
        writing_task = Task(
            description=f"""Create a clear, well-structured response that answers 
            the user's query: {query}
            
            The response should:
            - Directly answer the question
            - Include specific numbers and facts
            - Be concise but complete
            - Cite sources when appropriate""",
            agent=self.report_writer,
            expected_output="Clear and concise answer to the user's query"
        )
        
        # Create and run crew
        crew = Crew(
            agents=[self.document_retriever, self.financial_analyst, self.report_writer],
            tasks=[retrieval_task, analysis_task, writing_task],
            process=Process.sequential,
            verbose=True
        )
        
        try:
            result = crew.kickoff()
            
            return {
                "answer": str(result),
                "sources": rag_result["sources"],
                "success": True,
                "agent_outputs": {
                    "retrieval": "Completed",
                    "analysis": "Completed",
                    "writing": "Completed"
                }
            }
        except Exception as e:
            return {
                "answer": f"Error in agent analysis: {str(e)}",
                "sources": rag_result["sources"],
                "success": False
            }
    
    def quick_query(self, query: str) -> Dict:
        """
        Quick query using only RAG system (no CrewAI agents)
        
        Args:
            query: User's query
            
        Returns:
            Dictionary with answer
        """
        return self.rag_system.query_with_sources(query)
    
    def compare_documents(self, query1: str, query2: str) -> Dict:
        """
        Compare information across multiple queries
        
        Args:
            query1: First query
            query2: Second query
            
        Returns:
            Comparison results
        """
        result1 = self.quick_query(query1)
        result2 = self.quick_query(query2)
        
        # Create comparison task
        comparison_task = Task(
            description=f"""Compare the following two pieces of information:
            
            Query 1: {query1}
            Answer 1: {result1.get('answer', 'No answer')}
            
            Query 2: {query2}
            Answer 2: {result2.get('answer', 'No answer')}
            
            Provide a comparative analysis highlighting similarities, differences, 
            and key insights.""",
            agent=self.financial_analyst,
            expected_output="Comparative analysis of the two queries"
        )
        
        crew = Crew(
            agents=[self.financial_analyst],
            tasks=[comparison_task],
            process=Process.sequential,
            verbose=True
        )
        
        try:
            result = crew.kickoff()
            return {
                "comparison": str(result),
                "success": True
            }
        except Exception as e:
            return {
                "comparison": f"Error in comparison: {str(e)}",
                "success": False
            }
