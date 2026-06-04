#!/usr/bin/env python3
"""
Test hybrid search via API calls
"""
import requests
import json

API_BASE = "http://localhost:8000"

def test_search_query(query, description):
    """Test a search query and display results"""
    print(f"\n🔍 {description}")
    print(f"Query: '{query}'")
    print("=" * 60)

    try:
        response = requests.post(
            f"{API_BASE}/search",
            headers={"Content-Type": "application/json"},
            json={"query": query, "limit": 3}
        )

        if response.status_code == 200:
            results = response.json()

            for i, result in enumerate(results, 1):
                ad = result['ad']
                score = result['similarity_score']

                print(f"{i}. {ad['title']}")
                print(f"   Brand: {ad.get('brand', 'N/A')} | Price: €{ad['price']} | Score: {score:.4f}")

                # Check if we have hybrid search fields
                if 'vector_score' in result:
                    print(f"   🎯 Vector: {result['vector_score']:.4f} | Text: {result['text_score']:.4f}")
                if 'matched_fields' in result and result['matched_fields']:
                    print(f"   📍 Matched: {', '.join(result['matched_fields'])}")

                print(f"   📝 {ad['description'][:80]}...")
                print()
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")

    except Exception as e:
        print(f"❌ Request failed: {e}")

def main():
    """Run test queries to evaluate search performance"""
    print("🚀 TESTING HYBRID SEARCH IMPLEMENTATION")
    print("🔗 API Endpoint: " + API_BASE)

    # Test queries that should benefit from hybrid search
    test_cases = [
        ("MacBook Apple laptop", "Brand + Product Name (should boost brand match)"),
        ("MUJI table", "Brand-specific search (should boost brand match)"),
        ("japandi style furniture", "Style-based search (should use semantic similarity)"),
        ("€500 chair", "Price-specific search (semantic + exact match)"),
        ("professional work laptop", "Professional context (semantic)"),
        ("hotel chic accent", "Style description (semantic)")
    ]

    for query, description in test_cases:
        test_search_query(query, description)

    print("\n" + "="*60)
    print("📊 ANALYSIS COMPLETE")
    print("🔍 Check if results show vector_score/text_score to confirm hybrid search")

if __name__ == "__main__":
    main()