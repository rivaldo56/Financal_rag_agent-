# Quick Start Guide

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key (Get it from: https://makersuite.google.com/app/apikey)
- 4GB RAM (minimum)

## Setup (5 minutes)

### 1. Navigate to project directory
```bash
cd /home/rivaldo/codes/financial_rag
```

### 2. Run setup script
```bash
chmod +x setup.sh
./setup.sh
```

Or manually:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure API key
```bash
cp .env.example .env
nano .env  # or use your preferred editor
```

Add your Google Gemini API key:
```
GOOGLE_API_KEY=your-gemini-api-key-here
```

### 4. Run the application
```bash
python app.py
```

### 5. Open in browser
Navigate to: **http://localhost:8050**

## Usage

### Uploading Documents

1. **Click or drag** PDF files into the upload area
2. Click **"Process & Index Documents"** button
3. Wait for processing to complete (shows progress)

### Querying Documents

1. Select query mode:
   - **Quick Query**: Fast responses using RAG
   - **Deep Analysis**: Detailed analysis using CrewAI agents

2. Enter your question or click example queries

3. View the answer and source documents

### Example Queries

**Revenue Analysis:**
- "What was the total revenue for the last fiscal year?"
- "How did revenue grow compared to the previous year?"

**Expense Analysis:**
- "What are the major operating expenses?"
- "How did R&D expenses change year over year?"

**Risk Assessment:**
- "What are the main risk factors mentioned?"
- "What legal or regulatory risks does the company face?"

**Financial Health:**
- "What is the company's cash flow situation?"
- "What are the key financial highlights?"

**Comparative Analysis:**
- "Compare Q1 and Q2 performance"
- "How did margins change across quarters?"

## Tips

### For Best Results:

1. **Upload complete documents**: Annual reports work best when complete
2. **Use specific questions**: More specific = better answers
3. **Deep Analysis mode**: Use for complex queries requiring multi-step reasoning
4. **Quick mode**: Use for simple fact-finding queries

### Supported Document Types:

- ✅ Annual Reports (10-K)
- ✅ Quarterly Reports (10-Q)
- ✅ Financial Statements
- ✅ Investor Presentations
- ✅ Earnings Reports

## Troubleshooting

### "GOOGLE_API_KEY not found"
- Ensure `.env` file exists in project root
- Verify API key is correctly formatted (get from https://makersuite.google.com/app/apikey)
- Restart the application after adding the key

### "No content extracted from documents"
- Check if PDF is text-based (not scanned image)
- Try a different PDF file
- Ensure PDF is not encrypted

### "Memory error" or slow processing
- Process fewer documents at once
- Reduce chunk size in `document_processor.py`
- Close other applications

### Port already in use
Edit `app.py` and change the port:
```python
app.run_server(debug=True, host='0.0.0.0', port=8051)  # Change 8050 to 8051
```

## Advanced Configuration

### Change AI Model

Edit `app.py` or `rag_system.py`:
```python
# For better quality and larger context
model_name = "gemini-1.5-pro"

# For faster responses (default)
model_name = "gemini-pro"
```

### Adjust Chunk Size

Edit `document_processor.py`:
```python
chunk_size=1000,    # Increase for more context
chunk_overlap=200,  # Increase for better continuity
```

### Modify Number of Retrieved Documents

Edit `rag_system.py`:
```python
search_kwargs = {"k": 6}  # Retrieve 6 documents instead of 4
```

## Architecture Overview

```
User Query
    ↓
Dash UI (app.py)
    ↓
Query Mode Selection
    ↓
├─ Quick Mode ──→ RAG System ──→ Vector Store ──→ Response
    ↓                (rag_system.py)  (vector_store.py)
└─ Deep Mode ──→ CrewAI Agents ──→ RAG System ──→ Response
                 (crew_agents.py)
```

## Security Notes

- ⚠️ Never commit `.env` file to version control
- ⚠️ API keys are sensitive - keep them secure
- ⚠️ Use environment-specific API keys for production

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review error messages in terminal
3. Check Google AI Studio status (https://makersuite.google.com/)
4. Verify all dependencies are installed

## Next Steps

- Upload your first financial document
- Try the example queries
- Experiment with both query modes
- Explore the source documents shown in responses
