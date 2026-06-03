#!/usr/bin/env python3
"""
Script to download relevant, high-quality images for marketplace ads using Unsplash API
"""

import os
import requests
import json
import time
import hashlib
from pathlib import Path
from urllib.parse import urlparse

# Using multiple free image sources
# Pixabay - get a free API key at https://pixabay.com/api/docs/
PIXABAY_API_KEY = "demo"  # Free key available at pixabay.com/accounts/register/
PIXABAY_BASE = "https://pixabay.com/api/"

# Alternative: Lorem Picsum with controlled seeds for specific furniture types
LOREM_PICSUM_BASE = "https://picsum.photos"

# Fallback: Use curated high-quality placeholder images
PLACEHOLDER_IMAGES_BASE = "https://images.unsplash.com"

# Image directory
IMAGE_DIR = Path("images/ads")
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# Specific image search queries for each ad based on content analysis
AD_SPECIFIC_IMAGES = {
    "Scandinavian Oak Kitchen Table": {
        "query": "scandinavian oak kitchen table dining",
        "unsplash_source": "1600x1200/?scandinavian,dining,table,kitchen,oak",
        "keywords": ["scandinavian", "kitchen table", "oak wood", "minimal"]
    },
    "White Minimalist Desk": {
        "query": "minimalist white desk office",
        "unsplash_source": "1600x1200/?minimalist,desk,white,office,clean",
        "keywords": ["white desk", "minimalist", "office", "clean"]
    },
    "Industrial Bar Stools Set": {
        "query": "industrial bar stools metal wood",
        "unsplash_source": "1600x1200/?industrial,bar,stools,metal,wood",
        "keywords": ["bar stools", "industrial", "metal frame", "wood seat"]
    },
    "Modern Stainless Steel Kitchen Island": {
        "query": "stainless steel kitchen island modern",
        "unsplash_source": "1600x1200/?kitchen,island,steel,modern,professional",
        "keywords": ["kitchen island", "stainless steel", "modern", "professional"]
    },
    "Farmhouse Style Kitchen Hutch": {
        "query": "farmhouse kitchen hutch white cabinet",
        "unsplash_source": "1600x1200/?farmhouse,hutch,kitchen,white,cabinet",
        "keywords": ["farmhouse", "kitchen hutch", "white cabinet", "glass doors"]
    },
    "Large Toy Storage Ottoman": {
        "query": "storage ottoman toy box kids furniture",
        "unsplash_source": "1600x1200/?storage,ottoman,kids,toys,furniture",
        "keywords": ["storage ottoman", "toy box", "kids furniture", "fabric"]
    },
    "Professional MacBook Pro": {
        "query": "macbook pro laptop professional workspace",
        "unsplash_source": "1600x1200/?macbook,laptop,professional,workspace,apple",
        "keywords": ["MacBook Pro", "laptop", "professional", "Apple"]
    },
    "Scandinavian White Oak Dining Table": {
        "query": "scandinavian dining table oak white modern",
        "unsplash_source": "1600x1200/?scandinavian,dining,table,oak,modern",
        "keywords": ["scandinavian", "dining table", "oak", "white", "modern"]
    },
    "Modern Gray Fabric Armchair": {
        "query": "modern gray armchair fabric comfortable",
        "unsplash_source": "1600x1200/?armchair,gray,fabric,modern,comfortable",
        "keywords": ["armchair", "gray fabric", "modern", "comfortable"]
    },
    "Japandi Style Dining Table": {
        "query": "japandi dining table minimalist oak japanese",
        "unsplash_source": "1600x1200/?japandi,dining,table,minimalist,oak",
        "keywords": ["japandi", "dining table", "minimalist", "oak", "Japanese"]
    },
    "Teak Garden Dining Set": {
        "query": "teak outdoor dining set garden furniture",
        "unsplash_source": "1600x1200/?teak,outdoor,dining,garden,furniture",
        "keywords": ["teak", "outdoor dining", "garden furniture", "weather resistant"]
    },
    "Kids Study Desk with Bookshelf": {
        "query": "kids study desk bookshelf children furniture",
        "unsplash_source": "1600x1200/?kids,desk,bookshelf,study,children",
        "keywords": ["kids desk", "bookshelf", "study", "children furniture"]
    },
    "Modern Aluminum Garden Lounge Set": {
        "query": "aluminum outdoor lounge set modern garden",
        "unsplash_source": "1600x1200/?aluminum,outdoor,lounge,modern,garden",
        "keywords": ["aluminum", "outdoor lounge", "modern", "garden set"]
    },
    "Rustic Pine Dining Bench": {
        "query": "rustic pine bench dining farmhouse wood",
        "unsplash_source": "1600x1200/?rustic,pine,bench,dining,farmhouse",
        "keywords": ["rustic", "pine bench", "dining", "farmhouse", "wood"]
    }
}

def search_unsplash_image(query):
    """Search for images on Unsplash API"""
    url = f"{BASE_URL}/search/photos"
    headers = {
        "Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"
    }
    params = {
        "query": query,
        "per_page": 5,
        "orientation": "landscape",
        "order_by": "relevance"
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get("results", [])
        elif response.status_code == 401:
            print(f"   ⚠️  API key required for Unsplash. Using fallback method...")
            return None
        else:
            print(f"   ⚠️  Unsplash API error: {response.status_code}")
            return None
    except Exception as e:
        print(f"   ⚠️  Unsplash API error: {e}")
        return None

def get_unsplash_source_image(params):
    """Get image from Unsplash Source (no API key needed)"""
    return f"{UNSPLASH_SOURCE}/{params}"

def download_image(url, filename):
    """Download an image from URL and save it locally"""
    try:
        response = requests.get(url, stream=True, timeout=30)
        if response.status_code == 200:
            filepath = IMAGE_DIR / filename
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return str(filepath)
        else:
            print(f"   ❌ Error downloading: {response.status_code}")
            return None
    except Exception as e:
        print(f"   ❌ Download error: {e}")
        return None

def get_current_ads():
    """Fetch current ads from the local API"""
    try:
        response = requests.post(
            "http://localhost:8000/search",
            headers={"Content-Type": "application/json"},
            json={"query": "", "limit": 20}
        )
        if response.status_code == 200:
            ads_data = response.json()
            return [item["ad"] for item in ads_data]
        else:
            print(f"Error fetching ads: {response.status_code}")
            return []
    except Exception as e:
        print(f"Error fetching ads: {e}")
        return []

def main():
    """Main function to download relevant images for all ads"""
    print("🎨 Downloading relevant images for marketplace ads...")
    print("=" * 60)

    # Get current ads
    ads = get_current_ads()
    if not ads:
        print("❌ No ads found or error fetching ads")
        return

    print(f"📊 Found {len(ads)} ads to process")

    downloaded_images = {}
    success_count = 0

    for i, ad in enumerate(ads, 1):
        ad_id = ad["id"]
        title = ad["title"]

        print(f"\n🔄 Processing {i}/{len(ads)}: {title}")

        # Get specific image data for this ad
        image_data = AD_SPECIFIC_IMAGES.get(title)
        if not image_data:
            print(f"   ⚠️  No specific image mapping for: {title}")
            continue

        image_url = None
        source_info = {}

        # Try Unsplash API first
        if UNSPLASH_ACCESS_KEY != "demo":
            images = search_unsplash_image(image_data["query"])
            if images and len(images) > 0:
                best_image = images[0]
                image_url = best_image["urls"].get("regular") or best_image["urls"].get("small")
                source_info = {
                    'source': 'Unsplash API',
                    'photographer': best_image["user"]["name"],
                    'description': best_image.get("alt_description", title),
                    'unsplash_id': best_image["id"]
                }
                print(f"   📥 Using Unsplash API image by {best_image['user']['name']}")

        # Fallback to Unsplash Source
        if not image_url:
            image_url = get_unsplash_source_image(image_data["unsplash_source"])
            source_info = {
                'source': 'Unsplash Source',
                'description': title,
                'query_params': image_data["unsplash_source"]
            }
            print(f"   📥 Using Unsplash Source image")
            print(f"   🔍 Search terms: {', '.join(image_data['keywords'])}")

        # Create filename
        filename = f"{ad_id}.jpg"

        # Download the image
        if image_url:
            filepath = download_image(image_url, filename)

            if filepath:
                # Get file size
                file_size = os.path.getsize(filepath) if os.path.exists(filepath) else 0

                downloaded_images[ad_id] = {
                    "filepath": filepath,
                    "filename": filename,
                    "description": source_info.get('description', title),
                    "width": 1600,  # Standard size from our URLs
                    "height": 1200,
                    "source_info": source_info,
                    "search_keywords": image_data["keywords"],
                    "file_size": file_size
                }
                success_count += 1
                print(f"   ✅ Downloaded: {filename} ({file_size/1024:.1f}KB)")
            else:
                print(f"   ❌ Failed to download image")
        else:
            print(f"   ❌ No image URL found")

        # Be respectful to the services
        time.sleep(0.3)

    # Save metadata
    metadata_file = "images/relevant_images_metadata.json"
    with open(metadata_file, 'w') as f:
        json.dump(downloaded_images, f, indent=2)

    print(f"\n🎉 Relevant image download complete!")
    print(f"   📁 Images saved to: {IMAGE_DIR}")
    print(f"   📄 Metadata saved to: {metadata_file}")
    print(f"   ✅ Successfully downloaded: {success_count}/{len(ads)} images")

    if success_count < len(ads):
        failed_count = len(ads) - success_count
        print(f"   ⚠️  {failed_count} images failed to download")

    print(f"\n📋 Summary of downloaded images:")
    for ad_id, img_data in downloaded_images.items():
        print(f"   • {img_data['description'][:40]:<40} | {img_data['filename']}")

if __name__ == "__main__":
    main()