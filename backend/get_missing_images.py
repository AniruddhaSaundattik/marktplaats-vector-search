#!/usr/bin/env python3
"""
Script to get the missing 3 images with alternative URLs
"""

import os
import requests
import time
from pathlib import Path

# Image directory
IMAGE_DIR = Path("images/ads")

# Alternative URLs for the missing images
MISSING_IMAGES = {
    "Industrial Bar Stools Set": {
        "ad_id": "016e806a-015d-499e-88d8-6f7994817ee1",
        "url": "https://images.unsplash.com/photo-1506439773649-6e0eb8cfb237?w=1600&h=1200&fit=crop&crop=center",
        "description": "Industrial style bar stools with metal and wood"
    },
    "Farmhouse Style Kitchen Hutch": {
        "ad_id": "45dc00fd-1004-4024-8d0c-fc54e9eb1277",
        "url": "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=1600&h=1200&fit=crop&crop=center",
        "description": "White farmhouse style kitchen hutch"
    },
    "Modern Gray Fabric Armchair": {
        "ad_id": "81836bc0-9ce6-4fd8-95e1-0f56598c88b0",
        "url": "https://images.unsplash.com/photo-1567538096630-e0c55bd6374c?w=1600&h=1200&fit=crop&crop=center",
        "description": "Modern gray fabric armchair"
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

def main():
    print("📥 Downloading missing 3 images...")

    success_count = 0
    for title, data in MISSING_IMAGES.items():
        print(f"\n🔄 {title}")
        filename = f"{data['ad_id']}.jpg"

        filepath = download_image(data["url"], filename)
        if filepath:
            file_size = os.path.getsize(filepath) if os.path.exists(filepath) else 0
            print(f"   ✅ Downloaded: {filename} ({file_size/1024:.1f}KB)")
            success_count += 1
        else:
            print(f"   ❌ Failed to download")

        time.sleep(0.5)

    print(f"\n🏆 Downloaded {success_count}/3 missing images")

if __name__ == "__main__":
    main()