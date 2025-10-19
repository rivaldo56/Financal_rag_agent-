"""
Quick test script to verify Gemini API integration
Run this to check if your Gemini API key is working correctly
"""

import os
from dotenv import load_dotenv

def test_gemini_api():
    """Test Gemini API connection"""
    print("\n" + "="*50)
    print("Testing Google Gemini API Integration")
    print("="*50)
    
    # Load environment variables
    load_dotenv()
    
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        print("\n❌ GOOGLE_API_KEY not found!")
        print("Please set it in your .env file")
        print("\nSteps:")
        print("1. Get API key from: https://makersuite.google.com/app/apikey")
        print("2. Create .env file: cp .env.example .env")
        print("3. Add: GOOGLE_API_KEY=your-key-here")
        return False
    
    print(f"\n✅ API Key found: {api_key[:8]}...{api_key[-4:]}")
    
    # Test Gemini connection
    print("\n🔍 Testing Gemini API connection...")
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            temperature=0,
            google_api_key=api_key
        )
        
        print("✅ Gemini model initialized")
        
        # Test simple query
        print("\n🤖 Sending test query to Gemini...")
        response = llm.invoke("Say 'Gemini API is working!' in one short sentence.")
        
        print(f"✅ Response received: {response.content}")
        
        return True
        
    except ImportError as e:
        print(f"\n❌ Import error: {e}")
        print("Run: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"\n❌ API Error: {e}")
        print("\nPossible issues:")
        print("- Invalid API key")
        print("- API key not enabled")
        print("- Network connection issues")
        print("- Rate limit exceeded")
        return False

def test_embeddings():
    """Test HuggingFace embeddings"""
    print("\n" + "="*50)
    print("Testing HuggingFace Embeddings")
    print("="*50)
    
    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        
        print("\n📥 Loading embedding model (may take a moment on first run)...")
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        print("✅ Embedding model loaded")
        
        # Test embedding
        print("\n🔍 Testing embeddings...")
        test_text = "This is a test of the embedding system."
        embedding = embeddings.embed_query(test_text)
        
        print(f"✅ Embedding created: dimension={len(embedding)}")
        
        return True
        
    except ImportError as e:
        print(f"\n❌ Import error: {e}")
        print("Run: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "🚀"*25)
    print("Financial RAG - Gemini Integration Test")
    print("🚀"*25)
    
    results = []
    
    # Test Gemini API
    gemini_ok = test_gemini_api()
    results.append(("Gemini API", gemini_ok))
    
    # Test embeddings
    embeddings_ok = test_embeddings()
    results.append(("Embeddings", embeddings_ok))
    
    # Summary
    print("\n" + "="*50)
    print("Test Summary")
    print("="*50)
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "="*50)
    
    if all_passed:
        print("✅ All tests passed!")
        print("\nYour Gemini integration is ready to use.")
        print("\nNext steps:")
        print("1. Run: python app.py")
        print("2. Upload financial documents")
        print("3. Start querying!")
        return 0
    else:
        print("❌ Some tests failed.")
        print("\nPlease fix the issues above before running the app.")
        return 1

if __name__ == "__main__":
    exit(main())
