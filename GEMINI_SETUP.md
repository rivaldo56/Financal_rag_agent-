# Google Gemini API Setup Guide

This application uses **Google Gemini** instead of OpenAI for AI-powered financial document analysis.

## Why Gemini?

- ✅ **Cost-effective**: Competitive pricing compared to OpenAI
- ✅ **Large context window**: Gemini 1.5 Pro supports up to 1M tokens
- ✅ **Strong performance**: Excellent for text analysis and generation
- ✅ **Free tier available**: Generous free quota for development

## Getting Your API Key

### Step 1: Visit Google AI Studio
Go to: **https://makersuite.google.com/app/apikey**

### Step 2: Sign in
- Use your Google account to sign in
- Accept the terms of service if prompted

### Step 3: Create API Key
1. Click "Create API Key"
2. Select or create a Google Cloud project
3. Copy your API key

### Step 4: Configure Your Application
```bash
cd /home/rivaldo/codes/financial_rag
cp .env.example .env
nano .env
```

Add your key:
```
GOOGLE_API_KEY=your-actual-api-key-here
```

## Available Models

### gemini-pro (Default)
- **Best for**: Fast responses, general queries
- **Context**: 32,768 tokens
- **Cost**: Lower cost per request
- **Speed**: Faster response times

### gemini-1.5-pro
- **Best for**: Complex analysis, large documents
- **Context**: Up to 1,000,000 tokens
- **Cost**: Higher cost per request
- **Speed**: Slightly slower but handles more context

## Configuration

### Change Model in Code

Edit `rag_system.py` or `crew_agents.py`:

```python
# For standard queries (default)
model_name = "gemini-pro"

# For complex analysis with large context
model_name = "gemini-1.5-pro"
```

### Using Different Models

The application automatically uses:
- **RAG System**: `gemini-pro` for quick queries
- **CrewAI Agents**: `gemini-pro` for agent-based analysis

## Embeddings

Unlike OpenAI, this application uses **HuggingFace embeddings** for document vectorization:

- **Model**: `sentence-transformers/all-MiniLM-L6-v2`
- **Benefit**: No API calls needed for embeddings (runs locally)
- **Performance**: Fast and efficient
- **Cost**: Free!

## API Usage & Limits

### Free Tier
- 60 requests per minute
- 1,500 requests per day
- Perfect for development and testing

### Rate Limits
If you hit rate limits:
1. Add delays between requests
2. Upgrade to paid tier
3. Use caching to reduce API calls

### Monitoring Usage
Check your usage at: **https://makersuite.google.com/**

## Troubleshooting

### Error: "GOOGLE_API_KEY not found"
**Solution**: Ensure `.env` file exists with correct key

### Error: "API key not valid"
**Solutions**:
- Verify key is copied correctly (no extra spaces)
- Check if API key is enabled in Google Cloud Console
- Generate a new API key

### Error: "Resource exhausted" or "429 Too Many Requests"
**Solutions**:
- You've hit rate limits
- Wait a few minutes before retrying
- Consider upgrading to paid tier
- Implement request caching

### Error: "Failed to load model"
**Solution**: Check internet connection; HuggingFace model downloads on first run

### Slow Performance
**Solutions**:
- First run downloads embedding model (~90MB)
- Subsequent runs use cached model
- Use `gemini-pro` instead of `gemini-1.5-pro` for faster responses

## Cost Comparison

### Google Gemini Pricing (as of 2024)
- **Gemini Pro**: $0.00025 per 1K characters (input/output)
- **Gemini 1.5 Pro**: $0.00125 per 1K characters (input), $0.00375 (output)

### Example Cost Estimate
For a typical financial analysis query:
- Document retrieval: 4 chunks × 500 chars = 2,000 chars
- User query: 100 chars
- Response: 500 chars
- **Total**: ~2,600 chars = **$0.00065** per query with Gemini Pro

## Benefits of This Setup

### 1. **No Embedding API Costs**
HuggingFace embeddings run locally = $0 cost

### 2. **Flexible Model Selection**
Switch between models based on your needs

### 3. **Large Context Window**
Process longer documents with Gemini 1.5 Pro

### 4. **Privacy**
Embeddings generated locally; only queries sent to API

## Advanced Configuration

### Custom Temperature
Edit `rag_system.py`:
```python
def __init__(self, vectorstore_manager, model_name="gemini-pro", temperature=0.3):
    # Higher temperature = more creative responses
    # Lower temperature = more focused responses
```

### API Key from Environment
Alternative to `.env` file:
```bash
export GOOGLE_API_KEY="your-key-here"
python app.py
```

### Multiple API Keys
For production, consider:
```python
# Load balancing across multiple keys
api_keys = [
    os.getenv("GOOGLE_API_KEY_1"),
    os.getenv("GOOGLE_API_KEY_2"),
]
```

## Security Best Practices

1. ✅ **Never commit `.env` file** to version control
2. ✅ **Use environment-specific keys** for dev/prod
3. ✅ **Rotate keys periodically**
4. ✅ **Set up usage alerts** in Google Cloud Console
5. ✅ **Use API key restrictions** (HTTP referrers, IP addresses)

## Need Help?

- **Google AI Documentation**: https://ai.google.dev/docs
- **API Reference**: https://ai.google.dev/api
- **Google AI Studio**: https://makersuite.google.com/
- **Community Forum**: https://discuss.ai.google.dev/

## Migration from OpenAI

If you previously used OpenAI:

### What Changed
1. `OPENAI_API_KEY` → `GOOGLE_API_KEY`
2. `gpt-3.5-turbo` → `gemini-pro`
3. `gpt-4` → `gemini-1.5-pro`
4. OpenAI embeddings → HuggingFace embeddings

### What Stayed the Same
- All application features
- UI and user experience
- Document processing pipeline
- Vector store functionality
- CrewAI agent system

### Benefits of Migration
- ✅ Lower costs for embeddings (free!)
- ✅ Larger context windows
- ✅ Competitive pricing
- ✅ Generous free tier
