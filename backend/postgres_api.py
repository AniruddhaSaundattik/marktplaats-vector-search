"""
FastAPI Backend using PostgreSQL + pgvector with Image Support
Replaces the ChromaDB-based API with PostgreSQL implementation
"""
import os
import uuid
import shutil
from typing import List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import logging
from datetime import datetime
from PIL import Image
import aiofiles

from postgres_db_service import get_db, PostgresVectorDB

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models for API requests/responses
class AdCategory:
    FURNITURE = "furniture"
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    VEHICLES = "vehicles"
    TOYS_GAMES = "toys_games"
    BOOKS_MEDIA = "books_media"
    HOME_GARDEN = "home_garden"
    SPORTS = "sports"
    OTHER = "other"

class AdCondition:
    NEW = "new"
    AS_NEW = "as_new"
    GOOD = "good"
    REASONABLE = "reasonable"
    MODERATE = "moderate"

class AdCreate(BaseModel):
    title: str
    description: str
    price: float
    category: str
    condition: str
    location: str
    seller_name: str
    brand: Optional[str] = None
    size_dimensions: Optional[str] = None
    tags: List[str] = []
    style_tags: List[str] = []

class SearchRequest(BaseModel):
    query: str
    category: Optional[str] = None
    max_price: Optional[float] = None
    min_price: Optional[float] = None
    location: Optional[str] = None
    condition: Optional[str] = None
    limit: int = 10

class SearchResult(BaseModel):
    ad: dict
    similarity_score: float
    matched_fields: List[str]

# Initialize FastAPI app
app = FastAPI(
    title="Marktplaats Vector Search API with PostgreSQL",
    description="REST API for searching Marktplaats ads using PostgreSQL + pgvector with image support",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Initialize PostgreSQL database
db = get_db()

# Image upload configuration
UPLOAD_DIR = "uploads/images/ads"
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

async def save_upload_file(upload_file: UploadFile, destination_path: str) -> None:
    """Save uploaded file to destination"""
    os.makedirs(os.path.dirname(destination_path), exist_ok=True)
    async with aiofiles.open(destination_path, 'wb') as f:
        content = await upload_file.read()
        await f.write(content)

def get_image_info(file_path: str) -> dict:
    """Get image dimensions and other metadata"""
    try:
        with Image.open(file_path) as img:
            return {
                'width': img.width,
                'height': img.height,
                'format': img.format
            }
    except Exception:
        return {'width': None, 'height': None, 'format': None}

@app.get("/")
async def root():
    """Health check endpoint"""
    health = db.health_check()
    return {
        "message": "Marktplaats Vector Search API with PostgreSQL",
        "version": "2.0.0",
        **health
    }

@app.post("/ads", response_model=dict)
async def create_ad(ad_data: AdCreate):
    """Create a new ad"""
    try:
        ad_id = db.create_ad(ad_data.dict())
        return {"message": f"Ad '{ad_data.title}' created successfully", "ad_id": ad_id}
    except Exception as e:
        logger.error(f"Error creating ad: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ads/{ad_id}/images", response_model=dict)
async def upload_ad_image(
    ad_id: str,
    file: UploadFile = File(...),
    alt_text: str = Form(None),
    is_primary: bool = Form(False)
):
    """Upload an image for an ad"""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")

        file_extension = os.path.splitext(file.filename)[1].lower()
        if file_extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
            )

        # Check file size
        file_content = await file.read()
        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large. Max size: 10MB")

        # Generate unique filename
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)

        # Save file
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(file_content)

        # Get image info
        image_info = get_image_info(file_path)

        # Save to database
        image_data = {
            'filename': unique_filename,
            'original_filename': file.filename,
            'file_path': file_path,
            'file_size': len(file_content),
            'mime_type': file.content_type,
            'width': image_info.get('width'),
            'height': image_info.get('height'),
            'alt_text': alt_text,
            'is_primary': is_primary
        }

        image_id = db.add_image_to_ad(ad_id, image_data)

        return {
            "message": "Image uploaded successfully",
            "image_id": image_id,
            "filename": unique_filename,
            "file_path": f"/uploads/images/ads/{unique_filename}"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading image: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ads/{ad_id}")
async def get_ad(ad_id: str):
    """Get a specific ad by ID"""
    try:
        ad = db.get_ad_by_id(ad_id)
        if not ad:
            raise HTTPException(status_code=404, detail="Ad not found")
        return ad
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting ad: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search", response_model=List[SearchResult])
async def search_ads(search_request: SearchRequest):
    """Search for ads using semantic similarity"""
    try:
        results = db.search_ads(
            query=search_request.query,
            limit=search_request.limit,
            filters={
                'category': search_request.category,
                'max_price': search_request.max_price,
                'min_price': search_request.min_price,
                'location': search_request.location,
                'condition': search_request.condition
            }
        )
        return results
    except Exception as e:
        logger.error(f"Error searching ads: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search")
async def search_ads_get(
    query: str,
    category: Optional[str] = None,
    max_price: Optional[float] = None,
    min_price: Optional[float] = None,
    location: Optional[str] = None,
    condition: Optional[str] = None,
    limit: int = 10
):
    """Search for ads using GET request (easier for testing)"""
    try:
        search_request = SearchRequest(
            query=query,
            category=category,
            max_price=max_price,
            min_price=min_price,
            location=location,
            condition=condition,
            limit=limit
        )
        return await search_ads(search_request)
    except Exception as e:
        logger.error(f"Error in GET search: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/images/ads/{filename}")
async def get_ad_image(filename: str):
    """Serve an ad image file from our downloaded images"""
    file_path = os.path.join("../assets/images/ads", filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)

@app.get("/images/{subfolder}/{filename}")
async def get_image_from_subfolder(subfolder: str, filename: str):
    """Serve an image file from any subfolder within images directory"""
    file_path = os.path.join("../assets/images", subfolder, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)

@app.get("/images/{filename}")
async def get_image(filename: str):
    """Serve an image file from uploads directory"""
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        # Try the ads directory as fallback
        fallback_path = os.path.join("../assets/images/ads", filename)
        if os.path.exists(fallback_path):
            return FileResponse(fallback_path)
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return db.health_check()

@app.get("/stats")
async def get_database_stats():
    """Get database statistics"""
    try:
        return db.health_check()
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Utility endpoint for populating sample data
@app.post("/populate-sample-data")
async def populate_sample_data():
    """Add sample ads to the database for testing"""
    sample_ads = [
        {
            "title": "Japandi Style Dining Table",
            "description": "Beautiful minimalist oak dining table perfect for modern homes. Clean lines and natural wood finish.",
            "price": 450.00,
            "category": "furniture",
            "condition": "good",
            "location": "Amsterdam",
            "seller_name": "Emma van der Berg",
            "brand": "MUJI",
            "tags": ["handmade", "durable"],
            "style_tags": ["japandi", "minimalist", "modern"]
        },
        {
            "title": "Vintage Leather Armchair",
            "description": "Classic brown leather armchair in excellent condition. Perfect for reading corner.",
            "price": 280.00,
            "category": "furniture",
            "condition": "good",
            "location": "Utrecht",
            "seller_name": "Peter Janssen",
            "brand": "Unknown",
            "tags": ["vintage", "comfortable"],
            "style_tags": ["vintage", "classic"]
        },
        {
            "title": "Kids Bedroom Set with Toys Storage",
            "description": "Complete bedroom set for children including bed, desk, and toy storage. Bright and colorful.",
            "price": 320.00,
            "category": "furniture",
            "condition": "as_new",
            "location": "Rotterdam",
            "seller_name": "Lisa de Wit",
            "brand": "IKEA",
            "tags": ["kids", "colorful", "storage"],
            "style_tags": ["modern", "colorful"]
        },
        {
            "title": "Professional MacBook Pro",
            "description": "MacBook Pro 16-inch for professional work. Great for developers and designers.",
            "price": 1250.00,
            "category": "electronics",
            "condition": "good",
            "location": "The Hague",
            "seller_name": "Mark Johnson",
            "brand": "Apple",
            "tags": ["professional", "portable", "developer"],
            "style_tags": ["modern"]
        }
    ]

    try:
        created_count = 0
        for ad_data in sample_ads:
            try:
                ad_id = db.create_ad(ad_data)
                created_count += 1
                logger.info(f"Created sample ad: {ad_data['title']} (ID: {ad_id})")
            except Exception as e:
                logger.error(f"Failed to create sample ad {ad_data['title']}: {e}")

        return {
            "message": f"Successfully created {created_count} out of {len(sample_ads)} sample ads",
            "created_count": created_count,
            "total_count": len(sample_ads)
        }

    except Exception as e:
        logger.error(f"Error populating sample data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")