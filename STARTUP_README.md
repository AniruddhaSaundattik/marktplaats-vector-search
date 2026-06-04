# 🚀 Marktplaats Vector Search - Quick Start Guide

This guide will help you start all services (PostgreSQL, Backend API, and Frontend) with a single command.

## 📋 Prerequisites

Before running the startup script, make sure you have these installed:

### Required Software

1. **PostgreSQL** (version 12+)
   - macOS: `brew install postgresql@14`
   - Ubuntu: `sudo apt-get install postgresql postgresql-contrib`
   - Windows: Download from [PostgreSQL official site](https://www.postgresql.org/download/windows/)

2. **Python** (version 3.8+)
   - Check: `python3 --version` or `python --version`
   - Download from [python.org](https://www.python.org/downloads/)

3. **Node.js** (version 16+)
   - Check: `node --version`
   - Download from [nodejs.org](https://nodejs.org/)

4. **pgvector Extension** (Optional but recommended for vector search)
   - macOS: `brew install pgvector`
   - Ubuntu: Follow [pgvector installation guide](https://github.com/pgvector/pgvector#installation)
   - Windows: Follow [pgvector installation guide](https://github.com/pgvector/pgvector#installation)

## 🏃‍♂️ Quick Start

### Option 1: Automated Script (Recommended)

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

### Option 2: Manual Setup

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

## 🌐 Access the Application

Once all services are running:

- **Frontend Application**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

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

## 📊 Sample Data

The startup script automatically populates sample data. To manually add sample data:

```bash
curl -X POST "http://localhost:8000/populate-sample-data"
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

## 📁 Project Structure

```
marktplaats-vector-search/
├── start.sh              # Main startup script (macOS/Linux)
├── start.bat             # Windows startup script
├── backend/
│   ├── postgres_api.py   # FastAPI backend server
│   ├── postgres_db_service.py # Database service
│   ├── requirements-postgres.txt # Python dependencies
│   └── venv/            # Python virtual environment
├── frontend/
│   ├── src/             # React source code
│   ├── package.json     # Node.js dependencies
│   └── node_modules/    # Node.js dependencies (auto-created)
├── database/
│   ├── database_schema.sql # Database schema
│   └── add_fulltext_search.sql # Full-text search setup
└── assets/
    └── images/          # Image assets
```

## 🆘 Getting Help

If you encounter issues:

1. Check the troubleshooting section above
2. Look at the logs in the terminal where you ran the startup script
3. Verify all prerequisites are properly installed
4. Try the manual setup steps if the automated script fails

## 🎯 Next Steps

After successful startup:

1. Open http://localhost:5173 in your browser
2. Try searching for items like "japandi furniture" or "vintage chair"
3. Explore the API documentation at http://localhost:8000/docs
4. Check the database health at http://localhost:8000/health

Enjoy your Marktplaats Vector Search application! 🎉