#!/usr/bin/env python3
"""
Test script to demonstrate cache detection in the Accountants AI Agent
"""

import requests
import json
import time

# Backend configuration
BACKEND_URL = "http://localhost:8000"  # Adjust if running on different port

def test_cache_detection():
    """Test cache detection with similar questions"""
    
    print("🧪 Testing Cache Detection")
    print("=" * 50)
    
    # Test questions (similar but not identical)
    test_questions = [
        "What are the tax deductions for small businesses?",
        "What tax deductions can small businesses claim?",
        "How do I calculate depreciation for equipment?",
        "What is the depreciation calculation for business equipment?",
        "What are the requirements for filing quarterly taxes?",
        "When do I need to file quarterly tax returns?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 Question {i}: {question}")
        
        try:
            # Send query to backend
            response = requests.post(
                f"{BACKEND_URL}/api/v1/query",
                json={
                    "prompt": question,
                    "user": "test_user",
                    "use_rag": True,
                    "use_cache": True
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Check cache status
                cache_hit = result.get("cache_hit", False)
                cache_similarity = result.get("cache_similarity")
                original_question = result.get("original_question")
                
                if cache_hit:
                    print(f"✅ CACHE HIT!")
                    print(f"   Similarity: {cache_similarity:.1%}")
                    print(f"   Original: {original_question[:50]}...")
                    print(f"   Response time: {result['latency']}ms (cached)")
                else:
                    print(f"🆕 FRESH RESPONSE")
                    print(f"   Response time: {result['latency']}ms")
                    print(f"   Model: {result['model_used']}")
                
                print(f"   Response: {result['response'][:100]}...")
                
            else:
                print(f"❌ Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Request failed: {e}")
        
        # Small delay between requests
        time.sleep(1)
    
    print("\n" + "=" * 50)
    print("🎯 Cache Detection Summary:")
    print("• Look for 'CACHE HIT!' vs 'FRESH RESPONSE'")
    print("• Check similarity scores (higher = more similar)")
    print("• Compare response times (cached should be faster)")
    print("• Original questions show what was cached")

def get_cache_stats():
    """Get cache statistics"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/v1/cache/stats", timeout=10)
        if response.status_code == 200:
            stats = response.json()
            print("\n📊 Cache Statistics:")
            print(f"   Total prompts: {stats.get('total_prompts', 0)}")
            print(f"   Recent prompts (24h): {stats.get('recent_prompts', 0)}")
            print(f"   Cache window: {stats.get('cache_window_hours', 24)}h")
            print(f"   Similarity threshold: {stats.get('similarity_threshold', 0.85):.2f}")
        else:
            print("❌ Failed to get cache stats")
    except Exception as e:
        print(f"❌ Error getting cache stats: {e}")

if __name__ == "__main__":
    print("🚀 Accountants AI Agent - Cache Detection Test")
    print("Make sure the backend is running on http://localhost:8000")
    
    # Get cache stats first
    get_cache_stats()
    
    # Run cache detection test
    test_cache_detection() 