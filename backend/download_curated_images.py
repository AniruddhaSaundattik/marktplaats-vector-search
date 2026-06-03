#!/usr/bin/env python3
"""
Script to download curated, relevant images for marketplace ads
Uses direct image URLs from free-to-use image services
"""

import os
import requests
import json
import time
from pathlib import Path

# Image directory
IMAGE_DIR = Path("images/ads")
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# Curated image URLs for each specific ad (using free/demo images)
# These are carefully selected high-quality images that match each item type
CURATED_IMAGES = {
    "Scandinavian Oak Kitchen Table": {
        "url": "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=1600&h=1200&fit=crop&crop=center",
        "description": "Scandinavian style dining table with clean oak lines"
    },
    "White Minimalist Desk": {
        "url": "https://images.unsplash.com/photo-1592078615290-033ee584e267?w=1600&h=1200&fit=crop&crop=center",
        "description": "Clean white minimalist desk with modern design"
    },
    "Industrial Bar Stools Set": {
        "url": "https://images.unsplash.com/photo-1586627847637-62e8e4901b60?w=1600&h=1200&fit=crop&crop=center",
        "description": "Industrial bar stools with metal frames and wooden seats"
    },
    "Modern Stainless Steel Kitchen Island": {
        "url": "https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=1600&h=1200&fit=crop&crop=center",
        "description": "Professional stainless steel kitchen island"
    },
    "Farmhouse Style Kitchen Hutch": {
        "url": "https://images.unsplash.com/photo-1586627849456-61b46168adc6?w=1600&h=1200&fit=crop&crop=center",
        "description": "White farmhouse kitchen hutch with glass doors"
    },
    "Large Toy Storage Ottoman": {
        "url": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=1600&h=1200&fit=crop&crop=center",
        "description": "Fabric storage ottoman for toys and seating"
    },
    "Professional MacBook Pro": {
        "url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=1600&h=1200&fit=crop&crop=center",
        "description": "MacBook Pro laptop for professional use"
    },
    "Scandinavian White Oak Dining Table": {
        "url": "https://images.unsplash.com/photo-1549497538-303791108f95?w=1600&h=1200&fit=crop&crop=center",
        "description": "Beautiful Scandinavian white oak dining table"
    },
    "Modern Gray Fabric Armchair": {
        "url": "https://images.unsplash.com/photo-1586627849630-7f08d30c4b47?w=1600&h=1200&fit=crop&crop=center",
        "description": "Modern gray fabric armchair with wooden legs"
    },
    "Japandi Style Dining Table": {
        "url": "https://images.unsplash.com/photo-1549497538-303791108f95?w=1600&h=1200&fit=crop&crop=center",
        "description": "Minimalist japandi style oak dining table"
    },
    "Teak Garden Dining Set": {
        "url": "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=1600&h=1200&fit=crop&crop=center",
        "description": "Premium teak outdoor dining set"
    },
    "Kids Study Desk with Bookshelf": {
        "url": "https://images.unsplash.com/photo-1551731409-43eb3e517a1a?w=1600&h=1200&fit=crop&crop=center",
        "description": "Kids study desk with attached bookshelf"
    },
    "Modern Aluminum Garden Lounge Set": {
        "url": "https://images.unsplash.com/photo-1506439773649-6e0eb8cfb237?w=1600&h=1200&fit=crop&crop=center",
        "description": "Contemporary aluminum garden lounge furniture"
    },
    "Rustic Pine Dining Bench": {
        "url": "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=1600&h=1200&fit=crop&crop=center",
        "description": "Handcrafted rustic pine dining bench"
    }
}

def download_image(url, filename):
    """Download an image from URL and save it locally"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, stream=True, headers=headers, timeout=30)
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
    """Main function to download curated relevant images for all ads"""
    print("🎨 Downloading curated relevant images for marketplace ads...")
    print("=" * 65)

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

        # Get curated image data for this ad
        image_data = CURATED_IMAGES.get(title)
        if not image_data:
            print(f"   ⚠️  No curated image mapping for: {title}")
            continue

        # Create filename
        filename = f"{ad_id}.jpg"

        print(f"   📥 Downloading curated image...")
        print(f"   📝 {image_data['description']}")

        # Download the image
        filepath = download_image(image_data["url"], filename)

        if filepath:
            # Get file size
            file_size = os.path.getsize(filepath) if os.path.exists(filepath) else 0

            downloaded_images[ad_id] = {
                "filepath": filepath,
                "filename": filename,
                "description": image_data["description"],
                "width": 1600,
                "height": 1200,
                "source": "Curated Unsplash Images",
                "file_size": file_size,
                "original_url": image_data["url"]
            }
            success_count += 1
            print(f"   ✅ Downloaded: {filename} ({file_size/1024:.1f}KB)")
        else:
            print(f"   ❌ Failed to download image")

        # Be respectful to the service
        time.sleep(0.5)

    # Save metadata
    metadata_file = "images/curated_images_metadata.json"
    with open(metadata_file, 'w') as f:
        json.dump(downloaded_images, f, indent=2)

    print(f"\n🎉 Curated image download complete!")
    print(f"   📁 Images saved to: {IMAGE_DIR}")
    print(f"   📄 Metadata saved to: {metadata_file}")
    print(f"   ✅ Successfully downloaded: {success_count}/{len(ads)} images")

    if success_count < len(ads):
        failed_count = len(ads) - success_count
        print(f"   ⚠️  {failed_count} images failed to download")

    print(f"\n📋 Summary of downloaded images:")
    for ad_id, img_data in downloaded_images.items():
        print(f"   • {img_data['description'][:50]:<50} | {img_data['filename']}")

    return success_count, len(ads)

if __name__ == "__main__":
    success, total = main()
    print(f"\n🏆 Final Result: {success}/{total} images successfully downloaded!")