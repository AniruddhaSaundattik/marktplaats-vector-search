# Marktplaats Vector Search 🛍️✨

A modern, intelligent marketplace search application using semantic vector search with PostgreSQL + pgvector. Built for the BNL Hackathon to demonstrate AI-powered e-commerce search capabilities.

![Architecture](https://img.shields.io/badge/Architecture-Full%20Stack-blue)
![Backend](https://img.shields.io/badge/Backend-Python%20%2B%20FastAPI-green)
![Frontend](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-blue)
![Database](https://img.shields.io/badge/Database-PostgreSQL%20%2B%20pgvector-orange)

## 🚀 Features

- **🧠 Semantic Search**: Find items using natural language - search "comfortable reading chair" to find armchairs
- **🎯 Vector Similarity**: Powered by `all-MiniLM-L6-v2` embeddings for accurate semantic matching
- **🖼️ Visual Results**: High-quality images for each listing with responsive design
- **⚡ Fast Performance**: PostgreSQL with pgvector for lightning-fast vector operations
- **🎨 Modern UI**: Beautiful React interface with Tailwind CSS
- **📱 Responsive**: Works perfectly on desktop, tablet, and mobile
- **🔍 Smart Filtering**: Category, price, location, and condition filters
- **📊 Match Scores**: See how well each result matches your search

## 🏗️ Architecture

```
Frontend (React + TypeScript)
        ↓
Backend (FastAPI + Python)
        ↓
PostgreSQL + pgvector
        ↓
Semantic Search Engine (SentenceTransformers)
```

## 📁 Project Structure

```
marktplaats-vector-search/
├── backend/                    # Python FastAPI backend
│   ├── postgres_api.py        # Main API server
│   ├── postgres_db_service.py # Database service layer
│   ├── populate_ads.py        # Sample data scripts
│   └── requirements-postgres.txt
├── frontend/                   # React TypeScript frontend
│   ├── src/
│   ├── package.json
│   └── ...
├── database/                   # Database schema and migrations
│   └── database_schema.sql
├── assets/                     # Images and metadata
│   └── images/
│       └── ads/               # Ad images (named by UUID)
└── docs/                      # Documentation
```

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast Python web framework
- **PostgreSQL**: Robust relational database
- **pgvector**: PostgreSQL extension for vector operations
- **SentenceTransformers**: AI model for text embeddings
- **SQLAlchemy**: Database ORM

### Frontend
- **React 18**: Modern React with hooks
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first CSS framework
- **Vite**: Fast build tool and dev server
- **Lucide Icons**: Beautiful icon set

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- PostgreSQL 14+
- pgvector extension

### 1. Database Setup

```bash
# Install PostgreSQL and pgvector
brew install postgresql pgvector

# Start PostgreSQL
brew services start postgresql

# Create database
createdb marktplaats_vector_db

# Add pgvector extension
psql marktplaats_vector_db -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Run schema
psql marktplaats_vector_db -f database/database_schema.sql
```

### 2. Backend Setup

```bash
# Navigate to backend
cd backend/

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements-postgres.txt

# Start the API server
python3 postgres_api.py
```

The API will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
# Navigate to frontend
cd frontend/

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### 4. Populate Sample Data

```bash
cd backend/
python3 populate_ads.py
```

## 🎯 Usage

1. **Open the app**: Navigate to `http://localhost:5173`
2. **Search naturally**: Type queries like:
   - "scandinavian dining table"
   - "comfortable reading chair"
   - "modern kitchen island"
   - "kids study desk"
3. **View results**: See semantically matched items with images and details
4. **Filter results**: Use category, price, and condition filters

## 📊 API Endpoints

### Core Endpoints
- `GET /` - Health check and API info
- `POST /search` - Semantic search with filters
- `GET /ads/{id}` - Get specific ad details
- `POST /ads` - Create new ad
- `GET /images/ads/{filename}` - Serve ad images

### Example Search
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "comfortable reading chair",
    "limit": 10,
    "max_price": 500
  }'
```

## 🖼️ Image Management

Ad images are stored in `assets/images/ads/` with UUID-based filenames:
- Format: `{ad_id}.jpg`
- Example: `639b3baa-3fca-4bc9-acf4-4b722e35187f.jpg`
- Served at: `http://localhost:8000/images/ads/{filename}`

## 🧪 Sample Data

The application comes with 14 diverse sample ads:
- Furniture (tables, chairs, desks)
- Electronics (MacBook Pro)
- Home & Garden items
- Kids furniture
- Various styles (Scandinavian, Industrial, Farmhouse, Japandi)

## 🎨 Semantic Search Examples

The AI understands context and relationships:

| Search Query | Finds |
|-------------|-------|
| "work laptop" | MacBook Pro |
| "dining furniture" | Tables, chairs, benches |
| "japanese minimalist" | Japandi style items |
| "outdoor entertaining" | Garden dining sets |
| "kids study space" | Children's desks |

## 🔧 Development

### Environment Variables
```bash
# Optional: Custom database URL
DATABASE_URL=postgresql://user:pass@localhost:5432/marktplaats_vector_db
```

### Adding New Ads
```python
# Use the API or populate_ads.py script
new_ad = {
    "title": "Modern Coffee Table",
    "description": "Beautiful glass coffee table",
    "price": 299.99,
    "category": "furniture",
    "condition": "good",
    "location": "Amsterdam",
    "seller_name": "John Doe",
    "tags": ["modern", "glass"],
    "style_tags": ["contemporary", "minimalist"]
}
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make changes and add tests
4. Commit: `git commit -m 'Add feature'`
5. Push: `git push origin feature-name`
6. Create a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🏆 Hackathon Context

Built for the **BNL Hackathon** to demonstrate:
- AI-powered search in e-commerce
- Modern full-stack architecture
- Vector databases in production
- Semantic understanding of user queries
- Beautiful, responsive user interfaces

## 🙏 Acknowledgments

- **Sentence Transformers** for embeddings
- **pgvector** for vector operations
- **Unsplash** for sample images
- **BNL Hackathon** organizers

---

**Made with ❤️ for intelligent e-commerce search**