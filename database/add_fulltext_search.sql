-- Migration: Add Full-Text Search Support to Marktplaats Vector Search
-- This enhances the existing vector search with PostgreSQL's full-text search capabilities

-- Step 1: Add search vector column
ALTER TABLE ads ADD COLUMN IF NOT EXISTS search_vector tsvector;

-- Step 2: Create full-text search indexes
CREATE INDEX IF NOT EXISTS idx_ads_search_vector ON ads USING GIN(search_vector);

-- Step 3: Create function to generate search vector
CREATE OR REPLACE FUNCTION generate_search_vector(
    title_text TEXT,
    description_text TEXT,
    brand_text TEXT DEFAULT '',
    category_text TEXT DEFAULT ''
) RETURNS tsvector AS $$
BEGIN
    RETURN
        -- Title has highest weight (A)
        setweight(to_tsvector('english', COALESCE(title_text, '')), 'A') ||
        -- Brand also gets highest weight (A)
        setweight(to_tsvector('english', COALESCE(brand_text, '')), 'A') ||
        -- Description gets medium weight (B)
        setweight(to_tsvector('english', COALESCE(description_text, '')), 'B') ||
        -- Category gets lower weight (C)
        setweight(to_tsvector('english', COALESCE(category_text, '')), 'C');
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Step 4: Create trigger function to auto-update search vector
CREATE OR REPLACE FUNCTION update_search_vector_trigger()
RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector := generate_search_vector(
        NEW.title,
        NEW.description,
        NEW.brand,
        NEW.category
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Step 5: Create trigger for automatic updates
DROP TRIGGER IF EXISTS ads_search_vector_update ON ads;
CREATE TRIGGER ads_search_vector_update
    BEFORE INSERT OR UPDATE ON ads
    FOR EACH ROW
    EXECUTE FUNCTION update_search_vector_trigger();

-- Step 6: Populate existing data
UPDATE ads SET search_vector = generate_search_vector(title, description, brand, category);

-- Step 7: Add search ranking helper function
CREATE OR REPLACE FUNCTION calculate_text_rank(
    search_vec tsvector,
    query_text TEXT
) RETURNS REAL AS $$
DECLARE
    query_tsquery tsquery;
    rank_score REAL;
BEGIN
    -- Handle empty queries
    IF query_text IS NULL OR TRIM(query_text) = '' THEN
        RETURN 0.0;
    END IF;

    -- Try to create tsquery, fallback to plain text query if it fails
    BEGIN
        query_tsquery := plainto_tsquery('english', query_text);
    EXCEPTION
        WHEN OTHERS THEN
            RETURN 0.0;
    END;

    -- Calculate rank (0.0 to 1.0)
    rank_score := ts_rank_cd(
        search_vec,
        query_tsquery,
        1|4|32  -- Use normalization flags for better scoring
    );

    RETURN LEAST(rank_score, 1.0);  -- Cap at 1.0
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Step 8: Create hybrid search function
CREATE OR REPLACE FUNCTION hybrid_search(
    query_text TEXT,
    search_limit INTEGER DEFAULT 10,
    vector_weight REAL DEFAULT 0.7,
    text_weight REAL DEFAULT 0.3,
    similarity_threshold REAL DEFAULT 0.1
) RETURNS TABLE (
    ad_id UUID,
    vector_score REAL,
    text_score REAL,
    combined_score REAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        a.id as ad_id,
        GREATEST(0, 1 - (a.embedding <=> CAST('[' || array_to_string(string_to_array(query_text, ','), ',') || ']' AS vector))) as vector_score,
        calculate_text_rank(a.search_vector, query_text) as text_score,
        (vector_weight * GREATEST(0, 1 - (a.embedding <=> CAST('[' || array_to_string(string_to_array(query_text, ','), ',') || ']' AS vector))) +
         text_weight * calculate_text_rank(a.search_vector, query_text)) as combined_score
    FROM ads a
    WHERE
        -- Include results that match either vector similarity or text search
        (a.search_vector @@ plainto_tsquery('english', query_text) OR
         (a.embedding <=> CAST('[' || array_to_string(string_to_array(query_text, ','), ',') || ']' AS vector)) < (1 - similarity_threshold))
    ORDER BY combined_score DESC
    LIMIT search_limit;
END;
$$ LANGUAGE plpgsql;

-- Step 9: Add search statistics view
CREATE OR REPLACE VIEW search_stats AS
SELECT
    COUNT(*) as total_ads,
    COUNT(CASE WHEN search_vector IS NOT NULL THEN 1 END) as ads_with_search_vector,
    AVG(array_length(tsvector_to_array(search_vector), 1)) as avg_search_terms,
    COUNT(DISTINCT brand) as unique_brands,
    COUNT(DISTINCT category) as unique_categories
FROM ads;

-- Verification queries
SELECT 'Migration completed successfully!' as status;
SELECT * FROM search_stats;

-- Test the search vector generation
SELECT
    title,
    brand,
    search_vector,
    tsvector_to_array(search_vector) as search_terms
FROM ads
LIMIT 3;