#!/usr/bin/env python3
"""
Script to add image metadata for the 3 new japandi style furniture ads
"""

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

# New image data for the 3 ads
NEW_IMAGES = [
    {
        "ad_id": "734d975b-3b73-4738-a3fb-b7886ee15c55",
        "title": "Japandi Center Table",
        "filename": "734d975b-3b73-4738-a3fb-b7886ee15c55.jpg"
    },
    {
        "ad_id": "d647fb13-a9cd-4c9e-b577-5eef811b7569",
        "title": "Japandi Minimalist Sofa",
        "filename": "d647fb13-a9cd-4c9e-b577-5eef811b7569.jpg"
    },
    {
        "ad_id": "1843b211-e295-4b57-a56f-cbda86a8a865",
        "title": "Hotel Chic Accent Chair",
        "filename": "1843b211-e295-4b57-a56f-cbda86a8a865.jpg"
    }
]

def get_image_file_size(filename):
    """Get file size in bytes"""
    try:
        filepath = f"../assets/images/ads/{filename}"
        return os.path.getsize(filepath)
    except:
        return None

def add_image_metadata():
    """Add image metadata to the database for new ads"""
    print("📸 Adding image metadata for 3 new japandi style ads...")

    # Connect to database
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        print("✅ Connected to database")

        success_count = 0

        for i, img_data in enumerate(NEW_IMAGES, 1):
            print(f"\n📝 Processing {i}/3: {img_data['title']}")

            try:
                # Get file size
                file_size = get_image_file_size(img_data['filename'])
                filepath = f"../assets/images/ads/{img_data['filename']}"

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
                    img_data['ad_id'],                     # ad_id
                    img_data['filename'],                  # filename
                    img_data['filename'],                  # original_filename
                    filepath,                              # file_path
                    file_size,                            # file_size
                    'image/jpeg',                         # mime_type
                    1600,                                 # width (assumed)
                    1200,                                 # height (assumed)
                    img_data['title'],                    # alt_text
                    True,                                 # is_primary
                    1                                     # sort_order
                ))

                success_count += 1
                print(f"   ✅ Added image metadata for: {img_data['title']}")
                print(f"   📁 File: {img_data['filename']}")
                if file_size:
                    print(f"   📏 Size: {file_size/1024:.1f}KB")

            except Exception as e:
                print(f"   ❌ Failed to add image for {img_data['title']}: {e}")

        # Commit changes
        conn.commit()
        print(f"\n🎉 Successfully added {success_count}/{len(NEW_IMAGES)} image records")

        # Verify the results
        cur.execute("""
            SELECT COUNT(*) FROM ad_images;
        """)
        total_images = cur.fetchone()[0]
        print(f"📊 Total images in database: {total_images}")

    except Exception as e:
        print(f"❌ Database error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()
            print("🔒 Database connection closed")

def main():
    add_image_metadata()

if __name__ == "__main__":
    main()