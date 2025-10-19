"""
Test script to verify all components are working correctly
Run this after installation to check your setup
"""

import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test if all required packages can be imported"""
    print("\n🔍 Testing imports...")
    
    try:
        import langchain
        print("✅ LangChain")
    except ImportError as e:
        print(f"❌ LangChain: {e}")
        return False
    
    try:
        import crewai
        print("✅ CrewAI")
    except ImportError as e:
        print(f"❌ CrewAI: {e}")
        return False
    
    try:
        import chromadb
        print("✅ ChromaDB")
    except ImportError as e:
        print(f"❌ ChromaDB: {e}")
        return False
    
    try:
        import dash
        print("✅ Dash")
    except ImportError as e:
        print(f"❌ Dash: {e}")
        return False
    
    try:
        import plotly
        print("✅ Plotly")
    except ImportError as e:
        print(f"❌ Plotly: {e}")
        return False
    
    return True

def test_env():
    """Test if environment variables are set"""
    print("\n🔍 Testing environment variables...")
    
    load_dotenv()
    
    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key:
        masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
        print(f"✅ GOOGLE_API_KEY is set: {masked_key}")
        return True
    else:
        print("❌ GOOGLE_API_KEY is not set")
        print("   Please add it to your .env file")
        return False

def test_modules():
    """Test if custom modules can be imported"""
    print("\n🔍 Testing custom modules...")
    
    try:
        from document_processor import DocumentProcessor
        print("✅ DocumentProcessor")
    except ImportError as e:
        print(f"❌ DocumentProcessor: {e}")
        return False
    
    try:
        from vector_store import VectorStoreManager
        print("✅ VectorStoreManager")
    except ImportError as e:
        print(f"❌ VectorStoreManager: {e}")
        return False
    
    try:
        from rag_system import RAGSystem
        print("✅ RAGSystem")
    except ImportError as e:
        print(f"❌ RAGSystem: {e}")
        return False
    
    try:
        from crew_agents import FinancialAnalysisCrewAI
        print("✅ FinancialAnalysisCrewAI")
    except ImportError as e:
        print(f"❌ FinancialAnalysisCrewAI: {e}")
        return False
    
    return True

def test_directories():
    """Test if required directories can be created"""
    print("\n🔍 Testing directory creation...")
    
    test_dirs = ['./test_uploads', './test_chroma']
    
    try:
        for dir_path in test_dirs:
            os.makedirs(dir_path, exist_ok=True)
            print(f"✅ Created {dir_path}")
            
        # Clean up
        for dir_path in test_dirs:
            os.rmdir(dir_path)
            
        return True
    except Exception as e:
        print(f"❌ Error creating directories: {e}")
        return False

def main():
    """Run all tests"""
    print("="*50)
    print("Financial RAG - Component Testing")
    print("="*50)
    
    results = []
    
    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("Environment", test_env()))
    results.append(("Custom Modules", test_modules()))
    results.append(("Directories", test_directories()))
    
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
        print("✅ All tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Run: python app.py")
        print("2. Open: http://localhost:8050")
        return 0
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("- Run: pip install -r requirements.txt")
        print("- Create .env file with GOOGLE_API_KEY")
        return 1

if __name__ == "__main__":
    sys.exit(main())
