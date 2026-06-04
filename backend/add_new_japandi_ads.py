#!/usr/bin/env python3
"""
Script to add 3 new japandi style furniture ads
"""

import requests
import json

# API endpoint
API_BASE = "http://localhost:8000"

# New ads data based on the image names
new_ads = [
    {
        "title": "Japandi Center Table",
        "description": "Elegant japandi style center table with clean lines and natural wood finish. Perfect centerpiece for modern living rooms with minimalist aesthetic. Features sustainable materials and timeless design.",
        "price": 380.00,
        "category": "furniture",
        "condition": "as_new",
        "location": "Amsterdam",
        "seller_name": "Kenji Nakamura",
        "brand": "Muji",
        "size_dimensions": "120cm x 60cm x 45cm",
        "tags": ["handmade", "sustainable", "centerpiece"],
        "style_tags": ["japandi", "minimalist", "modern", "zen"]
    },
    {
        "title": "Japandi Minimalist Sofa",
        "description": "Comfortable japandi style sofa combining Japanese minimalism with Scandinavian functionality. Premium linen upholstery with solid oak frame. Perfect for modern living spaces.",
        "price": 1150.00,
        "category": "furniture",
        "condition": "new",
        "location": "Utrecht",
        "seller_name": "Astrid Larsson",
        "brand": "HAY",
        "size_dimensions": "180cm x 85cm x 75cm",
        "tags": ["comfortable", "premium", "linen", "oak"],
        "style_tags": ["japandi", "minimalist", "scandinavian", "modern"]
    },
    {
        "title": "Hotel Chic Accent Chair",
        "description": "Luxurious hotel-inspired accent chair with modern elegance. Premium velvet upholstery and brass accents. Perfect for creating a sophisticated reading corner or bedroom accent.",
        "price": 680.00,
        "category": "furniture",
        "condition": "new",
        "location": "Rotterdam",
        "seller_name": "Isabella Romano",
        "brand": "West Elm",
        "size_dimensions": "70cm x 75cm x 85cm",
        "tags": ["luxury", "velvet", "brass", "accent"],
        "style_tags": ["modern", "luxury", "contemporary", "chic"]
    }
]

def create_ads():
    print("🪑 Creating 3 new japandi style furniture ads...")

    created_ads = []

    for i, ad_data in enumerate(new_ads, 1):
        print(f"\n📝 Creating ad {i}/3: {ad_data['title']}")

        try:
            response = requests.post(
                f"{API_BASE}/ads",
                headers={"Content-Type": "application/json"},
                json=ad_data
            )

            if response.status_code == 200:
                result = response.json()
                ad_id = result["ad_id"]
                created_ads.append({
                    "ad_id": ad_id,
                    "title": ad_data["title"],
                    "original_image": get_image_filename(ad_data["title"])
                })
                print(f"   ✅ Created: {ad_id}")
                print(f"   📄 Title: {ad_data['title']}")
                print(f"   💰 Price: €{ad_data['price']}")
            else:
                print(f"   ❌ Failed: {response.status_code} - {response.text}")

        except Exception as e:
            print(f"   ❌ Error: {e}")

    return created_ads

def get_image_filename(title):
    """Map ad title to original image filename"""
    mapping = {
        "Japandi Center Table": "japandi_center_table.jpg",
        "Japandi Minimalist Sofa": "japandi_sofa.webp",
        "Hotel Chic Accent Chair": "hotel_chic.webp"
    }
    return mapping.get(title)

def main():
    created_ads = create_ads()

    if created_ads:
        print(f"\n🎉 Successfully created {len(created_ads)} new ads!")
        print("\n📋 Summary - Image Renaming Guide:")
        print("=" * 60)

        for ad in created_ads:
            print(f"Original: {ad['original_image']}")
            print(f"Rename to: {ad['ad_id']}.jpg")
            print(f"Ad: {ad['title']}")
            print("-" * 40)

        # Save renaming info to file
        with open("../assets/new_ads_renaming.json", "w") as f:
            json.dump(created_ads, f, indent=2)

        print(f"💾 Renaming info saved to: ../assets/new_ads_renaming.json")
    else:
        print("❌ No ads were created successfully")

if __name__ == "__main__":
    main()