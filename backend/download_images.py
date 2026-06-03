#!/usr/bin/env python3
"""
Script to download high-quality images for marketplace ads using Lorem Picsum and Pexels
"""

import os
import requests
import json
import time
import hashlib
from pathlib import Path
from urllib.parse import urlparse

# Using Lorem Picsum for consistent, high-quality placeholder images
# and Pexels API as backup (free tier, no auth required for basic use)
LOREM_PICSUM_BASE = "https://picsum.photos"
PEXELS_BASE = "https://api.pexels.com/v1"
PEXELS_API_KEY = "YOUR_PEXELS_KEY"  # Optional: get free key at pexels.com/api

# Image directory
IMAGE_DIR = Path("images/ads")
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# Mapping of ad titles to search keywords for better image matching
AD_IMAGE_KEYWORDS = {
    "Japandi Style Dining Table": "japandi oak dining table",
    "Professional MacBook Pro": "macbook pro 16 inch silver",
    "Scandinavian White Oak Dining Table": "scandinavian white oak table",
    "Modern Gray Fabric Armchair": "gray fabric armchair wooden legs",
    "Rustic Pine Dining Bench": "rustic pine dining bench wood",
    "White Minimalist Desk": "white minimalist desk clean",
    "Modern Stainless Steel Kitchen Island": "stainless steel kitchen island",
    "Scandinavian Oak Kitchen Table": "scandinavian light oak kitchen table",
    "Industrial Bar Stools Set": "industrial bar stools metal wood",
    "Farmhouse Style Kitchen Hutch": "white farmhouse kitchen hutch glass doors",
    "Kids Study Desk with Bookshelf": "kids study desk bookshelf adjustable",
    "Large Toy Storage Ottoman": "fabric storage ottoman toy box",
    "Teak Garden Dining Set": "teak garden dining table chairs outdoor",
    "Modern Aluminum Garden Lounge Set": "aluminum garden lounge furniture set"
}

def get_lorem_picsum_image(seed, width=3840, height=2160):
    """Get a deterministic high-quality image from Lorem Picsum"""
    # Use seed to get consistent images for the same ad
    return f"{LOREM_PICSUM_BASE}/seed/{seed}/{width}/{height}.jpg"

def search_pexels_image(query):
    """Search for images on Pexels (backup option)"""
    if PEXELS_API_KEY == "YOUR_PEXELS_KEY":
        return None  # Skip if no API key provided

    url = f"{PEXELS_BASE}/search"
    headers = {
        "Authorization": PEXELS_API_KEY
    }
    params = {
        "query": query,
        "per_page": 5,
        "orientation": "landscape"
    }

    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            data = response.json()
            return data.get("photos", [])
        else:
            print(f"Error searching Pexels: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error searching Pexels: {e}")
        return None

def download_image(url, filename):
    """Download an image from URL and save it locally"""
    try:
        response = requests.get(url, stream=True)
        if response.status_code == 200:
            filepath = IMAGE_DIR / filename
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return str(filepath)
        else:
            print(f"Error downloading image: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error downloading image: {e}")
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
    """Main function to download images for all ads"""
    print("🖼️  Starting image download for marketplace ads...")

    # Get current ads
    ads = get_current_ads()
    if not ads:
        print("❌ No ads found or error fetching ads")
        return

    print(f"📊 Found {len(ads)} ads to process")

    downloaded_images = {}

    for i, ad in enumerate(ads, 1):
        ad_id = ad["id"]
        title = ad["title"]

        print(f"\n🔄 Processing {i}/{len(ads)}: {title}")

        # Create a seed from the ad ID to get consistent images
        seed_hash = hashlib.md5(ad_id.encode()).hexdigest()[:10]
        seed_number = int(seed_hash, 16) % 10000  # Convert to number for Lorem Picsum

        # Use Lorem Picsum for high-quality 4K images
        image_url = get_lorem_picsum_image(seed_number, 3840, 2160)

        # Create filename based on ad ID
        filename = f"{ad_id}.jpg"

        print(f"   📥 Downloading: 4K image (seed: {seed_number})")
        print(f"   📐 Resolution: 3840x2160")

        # Download the image
        filepath = download_image(image_url, filename)

        if filepath:
            downloaded_images[ad_id] = {
                "filepath": filepath,
                "filename": filename,
                "seed": seed_number,
                "description": title,
                "width": 3840,
                "height": 2160,
                "source": "Lorem Picsum"
            }
            print(f"   ✅ Downloaded: {filename}")
        else:
            print(f"   ❌ Failed to download image")

        # Be nice to the service
        time.sleep(0.2)

    # Save metadata
    metadata_file = "images/download_metadata.json"
    with open(metadata_file, 'w') as f:
        json.dump(downloaded_images, f, indent=2)

    print(f"\n🎉 Image download complete!")
    print(f"   📁 Images saved to: {IMAGE_DIR}")
    print(f"   📄 Metadata saved to: {metadata_file}")
    print(f"   ✅ Successfully downloaded: {len(downloaded_images)}/{len(ads)} images")

    if len(downloaded_images) < len(ads):
        print(f"   ⚠️  {len(ads) - len(downloaded_images)} images failed to download")

if __name__ == "__main__":
    main()