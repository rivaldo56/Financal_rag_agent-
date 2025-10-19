# Financial RAG Application

A visual Retrieval-Augmented Generation (RAG) application for querying financial documents like annual reports using Google Gemini, LangChain, CrewAI, and ChromaDB.

## Features

- 📄 **Document Upload**: Upload PDF financial documents (annual reports, financial statements)
- 🔍 **Intelligent Search**: Query documents using natural language
- 🤖 **AI Agents**: CrewAI-powered agents for document analysis and query handling
- 💾 **Vector Storage**: ChromaDB for efficient document retrieval
- 📊 **Visual Interface**: Interactive Dash-based UI with Plotly visualizations

## Architecture

- **Google Gemini**: Large language model for text generation and analysis
- **LangChain**: Document processing, text splitting, and RAG chain
- **CrewAI**: Multi-agent system for financial analysis
- **ChromaDB**: Vector database for document embeddings
- **HuggingFace**: Sentence embeddings (all-MiniLM-L6-v2)
- **Dash + Plotly**: Interactive web interface

## Installation

1. Clone the repository:
```bash
cd /home/rivaldo/codes/financial_rag
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your Google Gemini API key
```

## Usage

1. Start the application:
```bash
python app.py
```

2. Open your browser and navigate to `http://localhost:8050`

3. Upload financial documents (PDF format)

4. Ask questions about your documents using natural language

## Example Queries

- "What was the revenue growth in the last fiscal year?"
- "Summarize the key financial highlights from the annual report"
- "What are the main risk factors mentioned?"
- "Compare the expenses across different quarters"

## Project Structure

```
financial_rag/
├── app.py                  # Main Dash application
├── document_processor.py   # Document processing and embedding
├── rag_system.py          # RAG implementation with LangChain
├── crew_agents.py         # CrewAI agent definitions
├── vector_store.py        # ChromaDB integration
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Requirements

- Python 3.8+
- Google Gemini API key (Get it from: https://makersuite.google.com/app/apikey)
- At least 4GB RAM recommended

## License

MIT License
