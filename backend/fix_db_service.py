#!/usr/bin/env python3
"""
Quick fix script to clean up the corrupted postgres_db_service.py file
"""

# First, let me read the file and clean it up
import os

# Read the corrupted file
with open('postgres_db_service.py', 'r') as f:
    content = f.read()

# Find where the corruption starts (after session.close())
lines = content.split('\n')
clean_lines = []
skip_lines = False

for i, line in enumerate(lines):
    # If we hit the corrupted section, stop including lines
    if 'session.close()' in line and i > 400:  # After line 400 to avoid the good one
        clean_lines.append(line)
        # Look ahead to see if the next lines are corrupted
        if i + 1 < len(lines) and '# Apply filters' in lines[i + 1]:
            skip_lines = True
            break

    if not skip_lines:
        clean_lines.append(line)

# Add the proper ending methods
clean_content = '\n'.join(clean_lines) + '''

    def add_image_to_ad(self, ad_id: str, image_data: Dict[str, Any]) -> str:
        """Add an image to an ad"""
        session = self.get_session()
        try:
            image = AdImage(
                ad_id=uuid.UUID(ad_id),
                filename=image_data['filename'],
                original_filename=image_data.get('original_filename'),
                file_path=image_data['file_path'],
                file_size=image_data.get('file_size'),
                mime_type=image_data.get('mime_type'),
                width=image_data.get('width'),
                height=image_data.get('height'),
                alt_text=image_data.get('alt_text'),
                is_primary=image_data.get('is_primary', False),
                sort_order=image_data.get('sort_order', 0)
            )

            session.add(image)
            session.commit()
            return str(image.id)

        except Exception as e:
            session.rollback()
            print(f"Error adding image: {e}")
            raise
        finally:
            session.close()

    def get_ad_by_id(self, ad_id: str) -> Optional[Dict[str, Any]]:
        """Get a single ad by ID"""
        session = self.get_session()
        try:
            ad = session.query(Ad).filter(Ad.id == uuid.UUID(ad_id)).first()
            if not ad:
                return None

            # Get tags
            tags = [tag.tag.name for tag in ad.ad_tags if tag.tag.tag_type == 'general']
            style_tags = [tag.tag.name for tag in ad.ad_tags if tag.tag.tag_type == 'style']

            # Get images
            images = []
            for image in ad.images:
                images.append({
                    'id': str(image.id),
                    'filename': image.filename,
                    'file_path': image.file_path,
                    'alt_text': image.alt_text,
                    'is_primary': image.is_primary,
                    'sort_order': image.sort_order
                })

            return {
                'id': str(ad.id),
                'title': ad.title,
                'description': ad.description,
                'price': float(ad.price),
                'category': ad.category,
                'condition': ad.condition,
                'location': ad.location,
                'seller_name': ad.seller_name,
                'brand': ad.brand,
                'size_dimensions': ad.size_dimensions,
                'date_posted': ad.created_at.isoformat(),
                'tags': tags,
                'style_tags': style_tags,
                'images': images
            }

        except Exception as e:
            print(f"Error getting ad: {e}")
            return None
        finally:
            session.close()

    def health_check(self) -> Dict[str, Any]:
        """Check database health and vector extension"""
        session = self.get_session()
        try:
            # Test basic connection
            session.execute(text("SELECT 1"))

            # Test pgvector extension
            result = session.execute(text("SELECT extname FROM pg_extension WHERE extname = 'vector'")).fetchone()
            vector_enabled = result is not None

            # Count ads
            ad_count = session.query(Ad).count()

            return {
                'status': 'healthy',
                'database': 'PostgreSQL',
                'vector_extension': vector_enabled,
                'ad_count': ad_count,
                'embedding_model': 'all-MiniLM-L6-v2',
                'embedding_dimensions': 384
            }

        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
        finally:
            session.close()

# Global database instance
db = PostgresVectorDB()

def get_db():
    """Get database instance"""
    return db
'''

# Write the cleaned content
with open('postgres_db_service_clean.py', 'w') as f:
    f.write(clean_content)

print("✅ Created clean version: postgres_db_service_clean.py")
print("📝 Now manually replacing the corrupted file...")