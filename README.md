# 🔍 Marktplaats Vector Search

**Advanced marketplace search platform with AI-powered vector search and intelligent cross-category discovery using thematic filters**

![Architecture](https://img.shields.io/badge/Architecture-Full%20Stack-blue)
![Backend](https://img.shields.io/badge/Backend-Python%20%2B%20FastAPI-green)
![Frontend](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-blue)
![Database](https://img.shields.io/badge/Database-PostgreSQL%20%2B%20pgvector-orange)

## 🚀 Overview

Marktplaats Vector Search revolutionizes marketplace discovery with AI-enhanced semantic search and intelligent cross-category exploration. Built with **PostgreSQL + pgvector** for high-performance vector similarity search, it features **thematic filtering** that helps users find items across different categories based on style, use case, and aesthetic preferences.

## ✨ Key Features

### 🧠 AI-Powered Vector Search
- **Semantic similarity search** using PostgreSQL + pgvector
- **Natural language queries** - search using descriptions like "japandi style furniture" or "kids bedroom with toys"
- **Multi-field matching** across titles, descriptions, tags, and image descriptions
- **Real-time search** with debounced queries for optimal performance
- **Hybrid search** combining vector similarity and traditional keyword matching

### 🎨 Cross-Category Theme Discovery
**Intelligent thematic filters that transcend traditional category boundaries:**

- **🏠 House Theme**: Living room, bedroom, kitchen, kids' room, bathroom, garden
- **🎭 Style Themes**: Japanese, Scandinavian, Industrial, Boho, Mid-century, Vintage
- **🏷️ Brand Themes**: IKEA, HEMA, and other popular brands
- **🚗 Cars Theme**: Sedan, SUV, hatchback, electric, classic, motorcycle
- **🏔️ Outdoor Theme**: Camping, hiking, cycling, water sports, fishing, garden tools
- **🎮 Hobbies Theme**: Art & crafts, music, books, board games, collectibles, DIY
- **👶 Parents Theme**: Baby gear, toys, kids clothes, strollers, safety, maternity
- **💻 Electronics Theme**: Phones, laptops, gaming, audio, cameras, smart home

### 🖼️ Visual Discovery
- **Interactive hero images** with clickable product pins
- **Style-based room visualization** for furniture discovery
- **Image-rich product cards** with hover effects
- **Visual category navigation** with themed hero sections

### 🔊 Voice Search Integration
- **Web Speech API** integration for hands-free searching
- **Real-time voice transcription** with error handling
- **Multi-browser compatibility** with graceful degradation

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
- **FastAPI** - High-performance async Python web framework
- **PostgreSQL** with **pgvector** extension for vector similarity search
- **PIL (Pillow)** for image processing and metadata extraction
- **OpenAI embeddings** for semantic text vectorization
- **CORS middleware** for cross-origin resource sharing

### Frontend
- **React 18** with **TypeScript** for type-safe development
- **Tailwind CSS** for responsive, utility-first styling
- **Lucide React** icons for consistent UI elements
- **Vite** for fast development and optimized builds

### Database
- **PostgreSQL 14+** as the primary database
- **pgvector extension** for vector similarity operations
- **Full-text search** capabilities for traditional keyword matching

## 🏃‍♂️ Quick Start

### Prerequisites
Before running the application, ensure you have these installed:

1. **PostgreSQL** (version 14+)
   - macOS: `brew install postgresql@14`
   - Ubuntu: `sudo apt-get install postgresql postgresql-contrib`
   - Windows: Download from [PostgreSQL official site](https://www.postgresql.org/download/windows/)

2. **Python** (version 3.8+)
   - Check: `python3 --version` or `python --version`
   - Download from [python.org](https://www.python.org/downloads/)

3. **Node.js** (version 16+)
   - Check: `node --version`
   - Download from [nodejs.org](https://nodejs.org/)

4. **pgvector Extension** (recommended for vector search)
   - macOS: `brew install pgvector`
   - Ubuntu/Windows: Follow [pgvector installation guide](https://github.com/pgvector/pgvector#installation)

### One-Command Startup (Recommended)

#### On macOS/Linux:
```bash
# Make the script executable (first time only)
chmod +x start.sh

# Run the startup script
./start.sh
```

#### On Windows:
```cmd
# Run the Windows batch file
start.bat
```

The startup script automatically:
1. Starts PostgreSQL service
2. Creates and configures the database (`marktplaats_vector_db`)
3. Sets up Python virtual environment
4. Installs backend dependencies
5. Starts FastAPI server (port 8000)
6. Installs frontend dependencies
7. Starts React development server (port 5173)
8. Populates sample data

### Manual Setup

If the automated script doesn't work, follow these steps:

#### 1. Start PostgreSQL
```bash
# macOS with Homebrew
brew services start postgresql@14

# Linux
sudo systemctl start postgresql

# Windows - PostgreSQL should auto-start as a service
```

#### 2. Setup Database
```bash
# Create database
createdb marktplaats_vector_db

# Enable pgvector extension (if available)
psql -d marktplaats_vector_db -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Run database schema
psql -d marktplaats_vector_db -f database/database_schema.sql
psql -d marktplaats_vector_db -f database/add_fulltext_search.sql
```

#### 3. Start Backend
```bash
cd backend

# Create virtual environment (first time only)
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate.bat  # Windows

# Install dependencies
pip install -r requirements-postgres.txt

# Set environment variable
export DATABASE_URL="postgresql://$(whoami)@localhost:5432/marktplaats_vector_db"

# Start backend server
python3 postgres_api.py
```

#### 4. Start Frontend (in a new terminal)
```bash
cd frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

### 🌐 Access Points
Once all services are running:

- **Frontend Application**: http://localhost:5173
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health
- **Backend API**: http://localhost:8000

## 🎯 Use Cases & Examples

### Smart Discovery
- **"japandi living room"** → Finds minimalist furniture across multiple brands
- **"kids bedroom with toys"** → Discovers furniture AND toys for children's spaces
- **"professional work setup"** → Returns laptops, desks, chairs, and accessories
- **"vintage retro classic"** → Cross-category search for vintage items

### Theme-Based Shopping
- Browse by **room type** (living room, bedroom, kitchen)
- Explore **style aesthetics** (Scandinavian, Industrial, Boho)
- Discover **brand-specific** collections (IKEA, HEMA)
- Find items by **lifestyle** (outdoor, hobbies, parenting)

### Visual Shopping Experience
- **Interactive product pins** on lifestyle images
- **Click-to-search** functionality on hero images
- **Visual category** switching with themed backgrounds
- **Hover effects** and smooth transitions

## 🔧 API Endpoints

```
POST /search              # Semantic vector search
GET  /search              # GET-based search for easy testing
POST /ads                 # Create new advertisement
GET  /ads/{ad_id}         # Get specific advertisement
POST /ads/{ad_id}/images  # Upload ad images
GET  /images/ads/{file}   # Serve ad images
GET  /health              # Database health check
POST /populate-sample-data # Add sample data
```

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

## 📊 Database Schema

- **ads table**: Core ad data with vector embeddings
- **ad_images table**: Image metadata and file paths
- **Vector indexes**: Optimized for similarity search
- **Full-text indexes**: Traditional search capabilities

## 🛠️ Troubleshooting

### Common Issues

#### PostgreSQL Issues
- **"postgresql: command not found"**: PostgreSQL is not installed
- **"could not connect to server"**: PostgreSQL service is not running
- **"database does not exist"**: Run `createdb marktplaats_vector_db`

#### Backend Issues
- **"Port 8000 already in use"**: Stop any other services on port 8000
- **"No module named 'X'"**: Make sure virtual environment is activated and dependencies are installed
- **"Database connection failed"**: Check DATABASE_URL and PostgreSQL status

#### Frontend Issues
- **"Port 5173 already in use"**: Stop any other services on port 5173
- **"command not found: npm"**: Node.js is not installed
- **"Network Error"**: Make sure backend is running on port 8000

### Manual Checks

1. **Check PostgreSQL is running**:
   ```bash
   pg_isready
   ```

2. **Check if ports are free**:
   ```bash
   lsof -i:8000  # Backend port
   lsof -i:5173  # Frontend port
   ```

3. **Check database connection**:
   ```bash
   psql -d marktplaats_vector_db -c "SELECT version();"
   ```

### Stopping Services

#### Using the Script:
- Press `Ctrl+C` when running `./start.sh`

#### Manually:
- Stop frontend: `Ctrl+C` in the npm terminal
- Stop backend: `Ctrl+C` in the Python terminal
- Stop PostgreSQL:
  ```bash
  # macOS
  brew services stop postgresql@14

  # Linux
  sudo systemctl stop postgresql
  ```

## 🔧 Configuration

### Database Configuration
- **Database Name**: `marktplaats_vector_db`
- **Default User**: Your system username
- **Default Host**: `localhost`
- **Default Port**: `5432`

To use custom database settings, set the `DATABASE_URL` environment variable:
```bash
export DATABASE_URL="postgresql://username:password@host:port/database"
```

### Port Configuration
- **Backend**: Port 8000 (configurable in `postgres_api.py`)
- **Frontend**: Port 5173 (configurable in `vite.config.js`)

## 📊 Sample Data

The startup script automatically populates sample data. To manually add sample data:

```bash
curl -X POST "http://localhost:8000/populate-sample-data"
```

## 🎯 Next Steps

After successful startup:

1. Open http://localhost:5173 in your browser
2. Try searching for items like "japandi furniture" or "vintage chair"
3. Explore the API documentation at http://localhost:8000/docs
4. Check the database health at http://localhost:8000/health

## 🌟 Future Enhancements

- **Machine learning recommendations** based on user behavior
- **Advanced image recognition** for automated tagging
- **Real-time price suggestions** using market analysis
- **Social features** with user ratings and reviews
- **Mobile app** with camera-based search
- **Multi-language support** for international markets

## 🆘 Getting Help

If you encounter issues:

1. Check the troubleshooting section above
2. Look at the logs in the terminal where you ran the startup script
3. Verify all prerequisites are properly installed
4. Try the manual setup steps if the automated script fails

## 🏆 Built for BNL Hackathon

This project demonstrates:
- **AI-powered search** in e-commerce platforms
- **Cross-category discovery** using thematic filtering
- **Modern full-stack architecture** with React and FastAPI
- **Vector databases** in production with PostgreSQL + pgvector
- **Semantic understanding** of user queries and intent
- **Beautiful, responsive interfaces** for enhanced user experience

---

**Built for the future of marketplace discovery** - where AI meets intuitive design to help users find exactly what they're looking for, even when they don't know exactly what that is.