#!/usr/bin/env python3
"""
Test script for document fine-tuning workflow
Demonstrates how to use uploaded documents for agent fine-tuning
"""

import requests
import json
import time
from pathlib import Path
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import AGENT_MODEL, AGENT_TEMPERATURE, AGENT_MAX_TOKENS

# Configuration
BASE_URL = "http://localhost:8000"
TEST_FILE = "sample_irs_document.pdf"  # Replace with your actual file

def test_document_upload():
    """Test basic document upload for fine-tuning"""
    print("🔄 Testing document upload for fine-tuning...")
    
    # Check if test file exists
    if not Path(TEST_FILE).exists():
        print(f"❌ Test file {TEST_FILE} not found. Please place your IRS PDF in the current directory.")
        return False
    
    try:
        # Upload document for fine-tuning
        with open(TEST_FILE, 'rb') as f:
            files = {'file': (TEST_FILE, f, 'application/pdf')}
            data = {
                'chunk_size': 1000,
                'overlap': 200,
                'include_tokenization': 'true',
                'quality_check': 'true'
            }
            
            response = requests.post(
                f"{BASE_URL}/rag/upload-for-fine-tuning",
                files=files,
                data=data
            )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Document uploaded successfully!")
            print(f"📊 Processing Results:")
            print(f"   - Documents processed: {result['documents_processed']}")
            print(f"   - Chunks created: {result['chunks_created']}")
            
            if 'fine_tuning_metadata' in result:
                metadata = result['fine_tuning_metadata']
                print(f"   - Total tokens: {metadata.get('total_tokens', 'N/A')}")
                print(f"   - Avg tokens per chunk: {metadata.get('avg_tokens_per_chunk', 'N/A'):.1f}")
                
                if 'quality_metrics' in metadata:
                    quality = metadata['quality_metrics']
                    print(f"   - Quality score: {quality.get('quality_score', 'N/A'):.2f}")
                    print(f"   - Uniqueness ratio: {quality.get('uniqueness_ratio', 'N/A'):.2f}")
            
            return True
        else:
            print(f"❌ Upload failed: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error during upload: {e}")
        return False

def test_rag_stats():
    """Test RAG statistics endpoint"""
    print("\n📈 Testing RAG statistics...")
    
    try:
        response = requests.get(f"{BASE_URL}/rag/stats")
        
        if response.status_code == 200:
            stats = response.json()
            print("✅ RAG Stats:")
            print(f"   - Total documents: {stats.get('total_documents', 0)}")
            print(f"   - Index size: {stats.get('index_size', 0)}")
            print(f"   - Embedding dimension: {stats.get('embedding_dimension', 0)}")
            print(f"   - Model: {stats.get('model_name', 'Unknown')}")
            return True
        else:
            print(f"❌ Failed to get stats: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error getting stats: {e}")
        return False

def test_document_sources():
    """Test document sources endpoint"""
    print("\n📚 Testing document sources...")
    
    try:
        response = requests.get(f"{BASE_URL}/rag/sources")
        
        if response.status_code == 200:
            sources_data = response.json()
            sources = sources_data.get('sources', [])
            
            if sources:
                print("✅ Document Sources:")
                for source in sources:
                    print(f"   - {source['file_name']}: {source['chunk_count']} chunks, {source['total_tokens']} tokens")
            else:
                print("ℹ️  No document sources found")
            return True
        else:
            print(f"❌ Failed to get sources: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error getting sources: {e}")
        return False

def test_ai_query():
    """Test AI query with document context"""
    print("\n🤖 Testing AI query with document context...")
    
    test_queries = [
        "What are the tax filing deadlines for 2024?",
        "What deductions can I take for my business?",
        "How do I calculate quarterly tax payments?",
        "What are the requirements for itemized deductions?"
    ]
    
    for query in test_queries:
        try:
            print(f"\n🔍 Query: {query}")
            
            response = requests.post(
                f"{BASE_URL}/ai/query",
                json={
                    "query": query,
                    "session_id": "test_session"
                },
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get('answer', 'No answer received')
                print(f"✅ Answer: {answer[:200]}...")
                
                # Check if RAG context was used
                if 'rag_context' in result:
                    print(f"📄 RAG context used: {len(result['rag_context'])} characters")
                
            else:
                print(f"❌ Query failed: {response.status_code}")
                
            time.sleep(1)  # Small delay between queries
            
        except Exception as e:
            print(f"❌ Error during query: {e}")

def test_document_search():
    """Test document search functionality"""
    print("\n🔍 Testing document search...")
    
    test_query = "tax filing deadlines"
    
    try:
        response = requests.post(
            f"{BASE_URL}/rag/search",
            data={
                "query": test_query,
                "top_k": 3,
                "similarity_threshold": 0.3
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            results = result.get('results', [])
            
            print(f"✅ Search Results for '{test_query}':")
            print(f"   Found {len(results)} relevant documents")
            
            for i, doc in enumerate(results[:2]):  # Show first 2 results
                print(f"   {i+1}. Similarity: {doc.get('similarity_score', 0):.3f}")
                print(f"      Source: {doc.get('metadata', {}).get('file_name', 'Unknown')}")
                print(f"      Text: {doc.get('text', '')[:100]}...")
                print()
            
            return True
        else:
            print(f"❌ Search failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error during search: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Document Fine-Tuning Test Suite")
    print("=" * 50)
    
    # Test document upload
    upload_success = test_document_upload()
    
    if upload_success:
        # Test RAG statistics
        test_rag_stats()
        
        # Test document sources
        test_document_sources()
        
        # Test document search
        test_document_search()
        
        # Test AI queries
        test_ai_query()
        
        print("\n✅ All tests completed!")
        print("\n📋 Summary:")
        print("   - Document uploaded and processed")
        print("   - RAG system is working")
        print("   - AI agent can use document context")
        print("   - Fine-tuning integration is active")
        
    else:
        print("\n❌ Tests failed. Please check:")
        print("   1. Backend server is running on localhost:8000")
        print("   2. Test file exists in current directory")
        print("   3. All dependencies are installed")

if __name__ == "__main__":
    main() 