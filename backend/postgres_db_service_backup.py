"""
PostgreSQL Database Service with pgvector support
Replaces ChromaDB with PostgreSQL + pgvector for production use
"""
import os
import uuid
import asyncio
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Text, DECIMAL, DateTime, Integer, Boolean, ForeignKey, func, and_, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from pgvector.sqlalchemy import Vector
from sentence_transformers import SentenceTransformer
import json
import numpy as np
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://aniruddha.saundattikar@localhost:5432/marktplaats_vector_db")

# SQLAlchemy setup
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Initialize sentence transformer model
model = SentenceTransformer('all-MiniLM-L6-v2')

class Ad(Base):
    __tablename__ = "ads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    price = Column(DECIMAL(10, 2), nullable=False)
    category = Column(String(50), nullable=False)
    condition = Column(String(50), nullable=False)
    location = Column(String(100), nullable=False)
    seller_name = Column(String(100), nullable=False)
    brand = Column(String(100), nullable=True)
    size_dimensions = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    embedding = Column(Vector(384))  # 384 dimensions for all-MiniLM-L6-v2

    # Relationships
    images = relationship("AdImage", back_populates="ad", cascade="all, delete-orphan")
    ad_tags = relationship("AdTag", back_populates="ad", cascade="all, delete-orphan")

class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    tag_type = Column(String(50), default='general')
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    ad_tags = relationship("AdTag", back_populates="tag")

class AdTag(Base):
    __tablename__ = "ad_tags"

    ad_id = Column(UUID(as_uuid=True), ForeignKey("ads.id", ondelete="CASCADE"), primary_key=True)
    tag_id = Column(Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)

    # Relationships
    ad = relationship("Ad", back_populates="ad_tags")
    tag = relationship("Tag", back_populates="ad_tags")

class AdImage(Base):
    __tablename__ = "ad_images"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ad_id = Column(UUID(as_uuid=True), ForeignKey("ads.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=True)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=True)
    mime_type = Column(String(100), nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    alt_text = Column(Text, nullable=True)
    is_primary = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    ad = relationship("Ad", back_populates="images")

class PostgresVectorDB:
    """PostgreSQL Vector Database Service with pgvector support"""

    def __init__(self):
        self.model = model
        self.session = SessionLocal()

    def __del__(self):
        if hasattr(self, 'session'):
            self.session.close()

    def get_session(self) -> Session:
        """Get a new database session"""
        return SessionLocal()

    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text using sentence transformer"""
        try:
            embedding = self.model.encode(text)
            return embedding.tolist()
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return [0.0] * 384  # Return zero vector on error

    def create_ad(self, ad_data: Dict[str, Any]) -> str:
        """Create a new ad with embedding"""
        session = self.get_session()
        try:
            # Create embedding from combined text
            combined_text = f"{ad_data.get('title', '')} {ad_data.get('description', '')} {ad_data.get('brand', '')} {' '.join(ad_data.get('tags', []))}"
            embedding = self.generate_embedding(combined_text)

            # Create ad object
            ad = Ad(
                title=ad_data['title'],
                description=ad_data['description'],
                price=float(ad_data['price']),
                category=ad_data['category'],
                condition=ad_data['condition'],
                location=ad_data['location'],
                seller_name=ad_data['seller_name'],
                brand=ad_data.get('brand'),
                size_dimensions=ad_data.get('size_dimensions'),
                embedding=embedding
            )

            session.add(ad)
            session.flush()  # Get the ad.id

            # Add tags
            if 'tags' in ad_data:
                self._add_tags_to_ad(session, ad.id, ad_data['tags'])

            if 'style_tags' in ad_data:
                self._add_tags_to_ad(session, ad.id, ad_data['style_tags'], tag_type='style')

            session.commit()
            return str(ad.id)

        except Exception as e:
            session.rollback()
            print(f"Error creating ad: {e}")
            raise
        finally:
            session.close()

    def _add_tags_to_ad(self, session: Session, ad_id: uuid.UUID, tag_names: List[str], tag_type: str = 'general'):
        """Add tags to an ad"""
        for tag_name in tag_names:
            # Get or create tag
            tag = session.query(Tag).filter_by(name=tag_name).first()
            if not tag:
                tag = Tag(name=tag_name, tag_type=tag_type)
                session.add(tag)
                session.flush()

            # Create ad_tag relationship
            ad_tag = AdTag(ad_id=ad_id, tag_id=tag.id)
            session.add(ad_tag)

    def search_ads(self, query: str, limit: int = 10, filters: Dict[str, Any] = None, use_hybrid: bool = True) -> List[Dict[str, Any]]:
        """Search ads using hybrid search (vector + full-text) or pure vector similarity"""
        if use_hybrid:
            return self.hybrid_search_ads(query, limit, filters)
        else:
            return self.vector_search_ads(query, limit, filters)

    def hybrid_search_ads(self, query: str, limit: int = 10, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Enhanced hybrid search combining vector similarity with full-text search"""
        session = self.get_session()
        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)

            # Hybrid search configuration
            vector_weight = 0.7  # 70% weight for semantic similarity
            text_weight = 0.3    # 30% weight for keyword matching
            min_similarity = 0.1  # Minimum similarity threshold

            # Build the hybrid search query
            sql_query = text("""
                WITH search_results AS (
                    SELECT
                        id, title, description, price, category, condition, location,
                        seller_name, brand, size_dimensions, created_at,

                        -- Vector similarity score (0.0 to 1.0)
                        GREATEST(0, 1 - (embedding <=> CAST(:query_embedding AS vector))) as vector_score,

                        -- Full-text search score (0.0 to 1.0)
                        CASE
                            WHEN search_vector @@ plainto_tsquery('english', :query_text) THEN
                                LEAST(1.0, ts_rank_cd(search_vector, plainto_tsquery('english', :query_text), 1|4|32))
                            ELSE 0.0
                        END as text_score,

                        -- Check if this is an exact title match (extra boost)
                        CASE
                            WHEN LOWER(title) LIKE '%' || LOWER(:query_text) || '%' THEN 1.2
                            ELSE 1.0
                        END as title_boost,

                        -- Check if this is a brand match (extra boost)
                        CASE
                            WHEN LOWER(COALESCE(brand, '')) LIKE '%' || LOWER(:query_text) || '%' THEN 1.15
                            ELSE 1.0
                        END as brand_boost,

                        -- Recency boost (newer ads get slight preference)
                        CASE
                            WHEN created_at >= NOW() - INTERVAL '7 days' THEN 1.05
                            WHEN created_at >= NOW() - INTERVAL '30 days' THEN 1.02
                            ELSE 1.0
                        END as recency_boost

                    FROM ads
                    WHERE
                        (:category IS NULL OR category = :category)
                        AND (:max_price IS NULL OR price <= :max_price)
                        AND (:min_price IS NULL OR price >= :min_price)
                        AND (:location IS NULL OR location ILIKE '%' || :location || '%')
                        AND (:condition IS NULL OR condition = :condition)
                        AND (
                            -- Include if matches text search OR vector similarity
                            search_vector @@ plainto_tsquery('english', :query_text) OR
                            (embedding <=> CAST(:query_embedding AS vector)) <= :similarity_threshold
                        )
                )
                SELECT
                    *,
                    -- Combined score with all boosts applied
                    ((:vector_weight * vector_score + :text_weight * text_score) *
                     title_boost * brand_boost * recency_boost) as combined_score
                FROM search_results
                ORDER BY combined_score DESC, vector_score DESC
                LIMIT :limit_val
            """)

            # Convert query embedding to PostgreSQL array format
            embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'

            # Prepare filter parameters
            filter_params = {
                'query_embedding': embedding_str,
                'query_text': query.strip(),
                'vector_weight': vector_weight,
                'text_weight': text_weight,
                'similarity_threshold': 1 - min_similarity,
                'category': filters.get('category') if filters else None,
                'max_price': filters.get('max_price') if filters else None,
                'min_price': filters.get('min_price') if filters else None,
                'location': filters.get('location') if filters else None,
                'condition': filters.get('condition') if filters else None,
                'limit_val': limit
            }

            raw_results = session.execute(sql_query, filter_params).fetchall()
            results = []

            for row in raw_results:
                # Get the full ad object for relationships
                ad = session.query(Ad).filter(Ad.id == row.id).first()
                if not ad:
                    continue

                # Extract scores from the query result
                vector_score = float(row.vector_score)
                text_score = float(row.text_score)
                combined_score = float(row.combined_score)

                # Get tags
                tags = [tag.tag.name for tag in ad.ad_tags if tag.tag.tag_type == 'general']
                style_tags = [tag.tag.name for tag in ad.ad_tags if tag.tag.tag_type == 'style']

                # Get primary image
                primary_image = None
                for image in ad.images:
                    if image.is_primary:
                        primary_image = {
                            'filename': image.filename,
                            'file_path': image.file_path,
                            'alt_text': image.alt_text
                        }
                        break

                # Determine which fields contributed to the match
                matched_fields = []
                if text_score > 0.1:
                    matched_fields.append('text_search')
                if vector_score > 0.3:
                    matched_fields.append('semantic_similarity')
                if row.title_boost > 1.0:
                    matched_fields.append('title_match')
                if row.brand_boost > 1.0:
                    matched_fields.append('brand_match')

                ad_dict = {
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
                    'primary_image': primary_image,
                    'images_description': primary_image['alt_text'] if primary_image else None
                }

                result = {
                    'ad': ad_dict,
                    'similarity_score': combined_score,  # Use combined score as main score
                    'vector_score': vector_score,
                    'text_score': text_score,
                    'matched_fields': matched_fields
                }
                results.append(result)

            return results

        except Exception as e:
            print(f"Error in hybrid search: {e}")
            # Fallback to vector search
            return self.vector_search_ads(query, limit, filters)
        finally:
            session.close()

    def vector_search_ads(self, query: str, limit: int = 10, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Original vector-only search method (kept for comparison)"""
        session = self.get_session()
        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)

            # Execute raw SQL query with vector operations (original implementation)
            sql_query = text("""
                SELECT id, title, description, price, category, condition, location, seller_name, brand, size_dimensions, created_at,
                       embedding <=> CAST(:query_embedding AS vector) AS distance,
                       1 - (embedding <=> CAST(:query_embedding AS vector)) AS similarity_score
                FROM ads
                WHERE (:category IS NULL OR category = :category)
                  AND (:max_price IS NULL OR price <= :max_price)
                  AND (:min_price IS NULL OR price >= :min_price)
                  AND (:location IS NULL OR location ILIKE '%' || :location || '%')
                  AND (:condition IS NULL OR condition = :condition)
                ORDER BY embedding <=> CAST(:query_embedding AS vector)
                LIMIT :limit_val
            """)

            # Convert query embedding to PostgreSQL array format
            embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'

            # Prepare filter parameters
            filter_params = {
                'query_embedding': embedding_str,
                'category': filters.get('category') if filters else None,
                'max_price': filters.get('max_price') if filters else None,
                'min_price': filters.get('min_price') if filters else None,
                'location': filters.get('location') if filters else None,
                'condition': filters.get('condition') if filters else None,
                'limit_val': limit
            }

            raw_results = session.execute(sql_query, filter_params).fetchall()
            results = []

            for row in raw_results:
                # Get the full ad object for relationships
                ad = session.query(Ad).filter(Ad.id == row.id).first()
                if not ad:
                    continue

                similarity_score = float(row.similarity_score)

                # Get tags
                tags = [tag.tag.name for tag in ad.ad_tags if tag.tag.tag_type == 'general']
                style_tags = [tag.tag.name for tag in ad.ad_tags if tag.tag.tag_type == 'style']

                # Get primary image
                primary_image = None
                for image in ad.images:
                    if image.is_primary:
                        primary_image = {
                            'filename': image.filename,
                            'file_path': image.file_path,
                            'alt_text': image.alt_text
                        }
                        break

                ad_dict = {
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
                    'primary_image': primary_image,
                    'images_description': primary_image['alt_text'] if primary_image else None
                }

                result = {
                    'ad': ad_dict,
                    'similarity_score': similarity_score,
                    'matched_fields': []  # Could be enhanced with field-level matching
                }
                results.append(result)

            return results

        except Exception as e:
            print(f"Error searching ads: {e}")
            return []
        finally:
            session.close()

    def add_image_to_ad(self, ad_id: str, image_data: Dict[str, Any]) -> str:
                    query_obj = query_obj.filter(Ad.price >= filters['min_price'])
                if filters.get('location'):
                    query_obj = query_obj.filter(Ad.location.ilike(f"%{filters['location']}%"))
                if filters.get('condition'):
                    query_obj = query_obj.filter(Ad.condition == filters['condition'])

            # Order by vector similarity (cosine distance) - use raw SQL for proper vector operations
            from sqlalchemy import text

            # Execute raw SQL query with vector operations
            sql_query = text("""
                SELECT id, title, description, price, category, condition, location, seller_name, brand, size_dimensions, created_at,
                       embedding <=> CAST(:query_embedding AS vector) AS distance,
                       1 - (embedding <=> CAST(:query_embedding AS vector)) AS similarity_score
                FROM ads
                WHERE (:category IS NULL OR category = :category)
                  AND (:max_price IS NULL OR price <= :max_price)
                  AND (:min_price IS NULL OR price >= :min_price)
                  AND (:location IS NULL OR location ILIKE '%' || :location || '%')
                  AND (:condition IS NULL OR condition = :condition)
                ORDER BY embedding <=> CAST(:query_embedding AS vector)
                LIMIT :limit_val
            """)

            # Convert query embedding to PostgreSQL array format
            embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'

            # Prepare filter parameters
            filter_params = {
                'query_embedding': embedding_str,
                'category': filters.get('category') if filters else None,
                'max_price': filters.get('max_price') if filters else None,
                'min_price': filters.get('min_price') if filters else None,
                'location': filters.get('location') if filters else None,
                'condition': filters.get('condition') if filters else None,
                'limit_val': limit
            }

            raw_results = session.execute(sql_query, filter_params).fetchall()
            results = []

            for row in raw_results:
                # Get the full ad object for relationships
                ad = session.query(Ad).filter(Ad.id == row.id).first()
                if not ad:
                    continue

                similarity_score = float(row.similarity_score)

                # Get tags
                tags = [tag.tag.name for tag in ad.ad_tags if tag.tag.tag_type == 'general']
                style_tags = [tag.tag.name for tag in ad.ad_tags if tag.tag.tag_type == 'style']

                # Get primary image
                primary_image = None
                for image in ad.images:
                    if image.is_primary:
                        primary_image = {
                            'filename': image.filename,
                            'file_path': image.file_path,
                            'alt_text': image.alt_text
                        }
                        break

                ad_dict = {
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
                    'primary_image': primary_image,
                    'images_description': primary_image['alt_text'] if primary_image else None
                }

                result = {
                    'ad': ad_dict,
                    'similarity_score': similarity_score,
                    'matched_fields': []  # Could be enhanced with field-level matching
                }
                results.append(result)

            return results

        except Exception as e:
            print(f"Error searching ads: {e}")
            return []
        finally:
            session.close()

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