-- Database Schema for Marktplaats Vector Search with Image Support
-- PostgreSQL + pgvector

-- Create the main ads table
CREATE TABLE ads (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    category VARCHAR(50) NOT NULL,
    condition VARCHAR(50) NOT NULL,
    location VARCHAR(100) NOT NULL,
    seller_name VARCHAR(100) NOT NULL,
    brand VARCHAR(100),
    size_dimensions VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    -- Vector column for semantic search (384 dimensions for all-MiniLM-L6-v2)
    embedding VECTOR(384),
    -- Full-text search column
    search_vector TSVECTOR
);

-- Create tags table for many-to-many relationship
CREATE TABLE tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    tag_type VARCHAR(50) DEFAULT 'general', -- 'general', 'style', 'brand', etc.
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Junction table for ads and tags
CREATE TABLE ad_tags (
    ad_id UUID REFERENCES ads(id) ON DELETE CASCADE,
    tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (ad_id, tag_id)
);

-- Images table for storing image metadata
CREATE TABLE ad_images (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ad_id UUID REFERENCES ads(id) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255),
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    mime_type VARCHAR(100),
    width INTEGER,
    height INTEGER,
    alt_text TEXT,
    is_primary BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_ads_category ON ads(category);
CREATE INDEX idx_ads_price ON ads(price);
CREATE INDEX idx_ads_location ON ads(location);
CREATE INDEX idx_ads_condition ON ads(condition);
CREATE INDEX idx_ads_created_at ON ads(created_at);

-- Vector search index using HNSW (Hierarchical Navigable Small World)
CREATE INDEX idx_ads_embedding ON ads USING hnsw (embedding vector_cosine_ops);

-- Full-text search index
CREATE INDEX idx_ads_search_vector ON ads USING GIN(search_vector);

-- Image indexes
CREATE INDEX idx_ad_images_ad_id ON ad_images(ad_id);
CREATE INDEX idx_ad_images_primary ON ad_images(ad_id, is_primary) WHERE is_primary = TRUE;

-- Tag indexes
CREATE INDEX idx_tags_name ON tags(name);
CREATE INDEX idx_tags_type ON tags(tag_type);
CREATE INDEX idx_ad_tags_ad_id ON ad_tags(ad_id);
CREATE INDEX idx_ad_tags_tag_id ON ad_tags(tag_id);

-- Function to automatically update search_vector when ads are inserted/updated
CREATE OR REPLACE FUNCTION update_ads_search_vector() RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector = to_tsvector('english',
        COALESCE(NEW.title, '') || ' ' ||
        COALESCE(NEW.description, '') || ' ' ||
        COALESCE(NEW.brand, '') || ' ' ||
        COALESCE(NEW.category, '') || ' ' ||
        COALESCE(NEW.location, '')
    );
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to update search vector
CREATE TRIGGER trigger_update_ads_search_vector
    BEFORE INSERT OR UPDATE ON ads
    FOR EACH ROW
    EXECUTE FUNCTION update_ads_search_vector();

-- Function to ensure only one primary image per ad
CREATE OR REPLACE FUNCTION ensure_single_primary_image() RETURNS TRIGGER AS $$
BEGIN
    IF NEW.is_primary = TRUE THEN
        -- Set all other images for this ad to non-primary
        UPDATE ad_images
        SET is_primary = FALSE
        WHERE ad_id = NEW.ad_id AND id != NEW.id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to ensure single primary image
CREATE TRIGGER trigger_ensure_single_primary_image
    BEFORE INSERT OR UPDATE ON ad_images
    FOR EACH ROW
    EXECUTE FUNCTION ensure_single_primary_image();

-- Create some initial tag data
INSERT INTO tags (name, tag_type) VALUES
    -- Style tags
    ('japandi', 'style'),
    ('scandinavian', 'style'),
    ('minimalist', 'style'),
    ('modern', 'style'),
    ('vintage', 'style'),
    ('retro', 'style'),
    ('mid-century', 'style'),
    ('classic', 'style'),
    ('rustic', 'style'),
    ('industrial', 'style'),

    -- General tags
    ('handmade', 'general'),
    ('professional', 'general'),
    ('educational', 'general'),
    ('outdoor', 'general'),
    ('indoor', 'general'),
    ('kids', 'general'),
    ('adult', 'general'),
    ('portable', 'general'),
    ('lightweight', 'general'),
    ('durable', 'general');

-- View for easy querying ads with their images and tags
CREATE VIEW ads_with_details AS
SELECT
    a.*,
    -- Primary image
    pi.filename as primary_image,
    pi.file_path as primary_image_path,
    pi.alt_text as primary_image_alt,
    -- Image count
    (SELECT COUNT(*) FROM ad_images ai WHERE ai.ad_id = a.id) as image_count,
    -- Tags as array
    ARRAY(
        SELECT t.name
        FROM ad_tags at
        JOIN tags t ON at.tag_id = t.id
        WHERE at.ad_id = a.id
    ) as tags,
    -- Style tags as array
    ARRAY(
        SELECT t.name
        FROM ad_tags at
        JOIN tags t ON at.tag_id = t.id
        WHERE at.ad_id = a.id AND t.tag_type = 'style'
    ) as style_tags
FROM ads a
LEFT JOIN ad_images pi ON a.id = pi.ad_id AND pi.is_primary = TRUE;

-- Function for vector similarity search
CREATE OR REPLACE FUNCTION search_ads_by_vector(
    query_embedding VECTOR(384),
    search_limit INTEGER DEFAULT 10,
    similarity_threshold FLOAT DEFAULT 0.0,
    price_min DECIMAL DEFAULT NULL,
    price_max DECIMAL DEFAULT NULL,
    category_filter VARCHAR DEFAULT NULL,
    location_filter VARCHAR DEFAULT NULL
) RETURNS TABLE(
    ad_id UUID,
    title VARCHAR,
    description TEXT,
    price DECIMAL,
    category VARCHAR,
    condition VARCHAR,
    location VARCHAR,
    seller_name VARCHAR,
    brand VARCHAR,
    similarity_score FLOAT,
    primary_image VARCHAR,
    tags TEXT[],
    style_tags TEXT[]
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        a.id,
        a.title,
        a.description,
        a.price,
        a.category,
        a.condition,
        a.location,
        a.seller_name,
        a.brand,
        1 - (a.embedding <=> query_embedding) AS similarity_score,
        awp.primary_image,
        awp.tags,
        awp.style_tags
    FROM ads a
    LEFT JOIN ads_with_details awp ON a.id = awp.id
    WHERE
        (price_min IS NULL OR a.price >= price_min) AND
        (price_max IS NULL OR a.price <= price_max) AND
        (category_filter IS NULL OR a.category = category_filter) AND
        (location_filter IS NULL OR a.location ILIKE '%' || location_filter || '%') AND
        (1 - (a.embedding <=> query_embedding)) >= similarity_threshold
    ORDER BY a.embedding <=> query_embedding
    LIMIT search_limit;
END;
$$ LANGUAGE plpgsql;