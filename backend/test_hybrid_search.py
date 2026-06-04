#!/usr/bin/env python3
"""
Test script to debug hybrid search implementation
"""

from postgres_db_service import get_db

def test_hybrid_search():
    """Test the hybrid search functionality"""
    db = get_db()

    print("🔬 Testing Hybrid Search Implementation")
    print("=" * 60)

    test_query = "MacBook Apple laptop"
    print(f"Query: {test_query}")
    print()

    try:
        # Test hybrid search
        print("📊 HYBRID SEARCH RESULTS:")
        print("-" * 30)
        hybrid_results = db.search_ads(test_query, limit=3, use_hybrid=True)

        for i, result in enumerate(hybrid_results, 1):
            print(f"{i}. {result['ad']['title']}")
            print(f"   Brand: {result['ad']['brand']}")
            print(f"   Combined Score: {result['similarity_score']:.4f}")

            if 'vector_score' in result:
                print(f"   Vector Score: {result['vector_score']:.4f}")
            if 'text_score' in result:
                print(f"   Text Score: {result['text_score']:.4f}")
            if 'matched_fields' in result:
                print(f"   Matched Fields: {result['matched_fields']}")
            print()

        print("\n📊 VECTOR-ONLY SEARCH RESULTS:")
        print("-" * 30)
        vector_results = db.search_ads(test_query, limit=3, use_hybrid=False)

        for i, result in enumerate(vector_results, 1):
            print(f"{i}. {result['ad']['title']}")
            print(f"   Brand: {result['ad']['brand']}")
            print(f"   Vector Score: {result['similarity_score']:.4f}")
            print()

    except Exception as e:
        print(f"❌ Error testing search: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_hybrid_search()