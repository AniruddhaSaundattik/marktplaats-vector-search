#!/usr/bin/env python3
"""
Script to populate image metadata in the database after downloading images
"""

import json
import os
import psycopg2
from pathlib import Path

# Database connection
DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "marktplaats_vector_db",
    "user": os.environ.get("USER", "postgres"),
    "password": ""
}

def get_image_file_size(filepath):
    """Get file size in bytes"""
    try:
        return os.path.getsize(filepath)
    except:
        return None

def populate_image_metadata():
    """Populate the ad_images table with downloaded image metadata"""
    print("📊 Starting image metadata population...")

    # Load image metadata
    metadata_file = "images/download_metadata.json"
    if not os.path.exists(metadata_file):
        print(f"❌ Metadata file not found: {metadata_file}")
        return

    with open(metadata_file, 'r') as f:
        images_metadata = json.load(f)

    print(f"📥 Loaded metadata for {len(images_metadata)} images")

    # Connect to database
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        print("✅ Connected to database")

        # Clear existing image records first (optional - remove if you want to keep existing)
        cur.execute("DELETE FROM ad_images;")
        print("🧹 Cleared existing image records")

        success_count = 0

        for ad_id, metadata in images_metadata.items():
            try:
                # Get file size
                file_size = get_image_file_size(metadata['filepath'])

                # Insert image metadata
                cur.execute("""
                    INSERT INTO ad_images (
                        ad_id, filename, original_filename, file_path,
                        file_size, mime_type, width, height,
                        alt_text, is_primary, sort_order
                    ) VALUES (
                        %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s
                    )
                """, (
                    ad_id,                              # ad_id
                    metadata['filename'],               # filename
                    metadata['filename'],               # original_filename
                    metadata['filepath'],               # file_path
                    file_size,                         # file_size
                    'image/jpeg',                      # mime_type
                    metadata['width'],                  # width
                    metadata['height'],                # height
                    metadata['description'],            # alt_text
                    True,                              # is_primary (each ad gets one primary image)
                    1                                  # sort_order
                ))

                success_count += 1
                print(f"   ✅ Added image for ad: {ad_id[:8]}...")

            except Exception as e:
                print(f"   ❌ Failed to add image for ad {ad_id[:8]}...: {e}")

        # Commit changes
        conn.commit()
        print(f"\n🎉 Successfully populated {success_count}/{len(images_metadata)} image records")

        # Verify the results
        cur.execute("""
            SELECT COUNT(*) FROM ad_images;
        """)
        total_images = cur.fetchone()[0]
        print(f"📊 Total images in database: {total_images}")

        # Show some sample data
        cur.execute("""
            SELECT a.title, ai.filename, ai.width, ai.height, ai.file_size
            FROM ads a
            JOIN ad_images ai ON a.id = ai.ad_id
            LIMIT 5;
        """)
        sample_data = cur.fetchall()

        print("\n📋 Sample image data:")
        for row in sample_data:
            title, filename, width, height, file_size = row
            file_size_mb = f"{file_size / (1024*1024):.1f}MB" if file_size else "unknown"
            print(f"   • {title[:40]:<40} | {filename[:20]:<20} | {width}x{height} | {file_size_mb}")

    except Exception as e:
        print(f"❌ Database error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()
            print("🔒 Database connection closed")

if __name__ == "__main__":
    populate_image_metadata()