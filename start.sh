#!/bin/bash

# Marktplaats Vector Search - Complete Startup Script
# This script starts all services: PostgreSQL, Backend API, and Frontend

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
DB_NAME="marktplaats_vector_db"
DB_USER="${USER}"  # Use current user
BACKEND_PORT=8000
FRONTEND_PORT=5173

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if a port is available
is_port_available() {
    ! lsof -i:"$1" >/dev/null 2>&1
}

# Function to wait for service to be ready
wait_for_service() {
    local url=$1
    local service_name=$2
    local max_attempts=30
    local attempt=0

    print_status "Waiting for $service_name to be ready..."

    while [ $attempt -lt $max_attempts ]; do
        if curl -s "$url" >/dev/null 2>&1; then
            print_success "$service_name is ready!"
            return 0
        fi

        attempt=$((attempt + 1))
        echo -n "."
        sleep 2
    done

    echo
    print_error "$service_name failed to start after $((max_attempts * 2)) seconds"
    return 1
}

# Cleanup function for graceful shutdown
cleanup() {
    print_warning "Shutting down services..."

    # Kill background processes
    if [ ! -z "$BACKEND_PID" ] && kill -0 $BACKEND_PID 2>/dev/null; then
        print_status "Stopping backend server (PID: $BACKEND_PID)"
        kill $BACKEND_PID
    fi

    if [ ! -z "$FRONTEND_PID" ] && kill -0 $FRONTEND_PID 2>/dev/null; then
        print_status "Stopping frontend server (PID: $FRONTEND_PID)"
        kill $FRONTEND_PID
    fi

    # Note: We don't stop PostgreSQL as it might be used by other applications
    print_success "Cleanup completed"
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

print_status "🚀 Starting Marktplaats Vector Search Application"
echo "=================================================="

# 1. Check system dependencies
print_status "Checking system dependencies..."

# Check for PostgreSQL
if ! command_exists psql; then
    print_error "PostgreSQL is not installed. Please install it first:"
    echo "  macOS: brew install postgresql@14"
    echo "  Ubuntu: sudo apt-get install postgresql postgresql-contrib"
    exit 1
fi

# Check for Python
if ! command_exists python3; then
    print_error "Python 3 is not installed. Please install Python 3.8+."
    exit 1
fi

# Check for Node.js
if ! command_exists node; then
    print_error "Node.js is not installed. Please install Node.js 16+."
    exit 1
fi

# Check for npm
if ! command_exists npm; then
    print_error "npm is not installed. Please install npm."
    exit 1
fi

print_success "All system dependencies are available"

# 2. Check and start PostgreSQL
print_status "Checking PostgreSQL service..."

if ! pgrep -x "postgres" > /dev/null; then
    print_status "Starting PostgreSQL service..."

    # Different start methods for different systems
    if command_exists brew; then
        # macOS with Homebrew
        if brew services list | grep -q "postgresql.*stopped"; then
            brew services start postgresql@14 || brew services start postgresql
        fi
    elif command_exists systemctl; then
        # Linux with systemd
        sudo systemctl start postgresql
    else
        # Manual start
        pg_ctl -D /usr/local/var/postgres start
    fi

    sleep 3
fi

# Verify PostgreSQL is running
if ! pg_isready -q; then
    print_error "PostgreSQL is not running. Please start it manually and run this script again."
    exit 1
fi

print_success "PostgreSQL is running"

# 3. Setup database
print_status "Setting up database..."

# Check if database exists
if ! psql -lqt | cut -d \| -f 1 | grep -qw "$DB_NAME"; then
    print_status "Creating database: $DB_NAME"
    createdb "$DB_NAME"
fi

# Check if pgvector extension is available
if ! psql -d "$DB_NAME" -tAc "SELECT 1 FROM pg_available_extensions WHERE name='vector';" | grep -q 1; then
    print_warning "pgvector extension not available. Please install it:"
    echo "  macOS: brew install pgvector"
    echo "  Ubuntu: Follow pgvector installation guide"
    print_warning "Continuing without vector search capability..."
else
    # Enable pgvector extension
    psql -d "$DB_NAME" -c "CREATE EXTENSION IF NOT EXISTS vector;" >/dev/null 2>&1
    print_success "pgvector extension enabled"
fi

# Run database schema
if [ -f "database/database_schema.sql" ]; then
    print_status "Setting up database schema..."
    if psql -d "$DB_NAME" -f "database/database_schema.sql" >/dev/null 2>&1; then
        print_success "Database schema created"
    else
        print_warning "Database schema might already exist"
    fi
fi

# Run additional SQL files
if [ -f "database/add_fulltext_search.sql" ]; then
    print_status "Adding full-text search capabilities..."
    psql -d "$DB_NAME" -f "database/add_fulltext_search.sql" >/dev/null 2>&1 || true
fi

print_success "Database setup completed"

# 4. Setup Python backend
print_status "Setting up Python backend..."

cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_status "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Install/upgrade pip
pip install --upgrade pip >/dev/null 2>&1

# Install Python dependencies
if [ -f "requirements-postgres.txt" ]; then
    print_status "Installing Python dependencies..."
    pip install -r requirements-postgres.txt >/dev/null 2>&1
    print_success "Python dependencies installed"
else
    print_error "requirements-postgres.txt not found"
    exit 1
fi

# Check if backend port is available
if ! is_port_available $BACKEND_PORT; then
    print_error "Port $BACKEND_PORT is already in use. Please stop the service using that port."
    exit 1
fi

# Start backend server
print_status "Starting backend server on port $BACKEND_PORT..."
export DATABASE_URL="postgresql://$DB_USER@localhost:5432/$DB_NAME"
python3 postgres_api.py &
BACKEND_PID=$!

cd ..

# Wait for backend to be ready
if ! wait_for_service "http://localhost:$BACKEND_PORT" "Backend API"; then
    cleanup
    exit 1
fi

# 5. Setup Node.js frontend
print_status "Setting up Node.js frontend..."

cd frontend

# Install npm dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    print_status "Installing Node.js dependencies..."
    npm install >/dev/null 2>&1
    print_success "Node.js dependencies installed"
fi

# Check if frontend port is available
if ! is_port_available $FRONTEND_PORT; then
    print_error "Port $FRONTEND_PORT is already in use. Please stop the service using that port."
    cleanup
    exit 1
fi

# Start frontend development server
print_status "Starting frontend development server on port $FRONTEND_PORT..."
npm run dev &
FRONTEND_PID=$!

cd ..

# Wait for frontend to be ready
if ! wait_for_service "http://localhost:$FRONTEND_PORT" "Frontend Dev Server"; then
    cleanup
    exit 1
fi

# 6. Populate sample data (optional)
print_status "Populating sample data..."
if curl -s -X POST "http://localhost:$BACKEND_PORT/populate-sample-data" >/dev/null 2>&1; then
    print_success "Sample data populated"
else
    print_warning "Could not populate sample data (this is optional)"
fi

# 7. Final status
echo
print_success "🎉 All services are running successfully!"
echo "=================================================="
echo
echo -e "${GREEN}Frontend:${NC} http://localhost:$FRONTEND_PORT"
echo -e "${GREEN}Backend API:${NC} http://localhost:$BACKEND_PORT"
echo -e "${GREEN}API Docs:${NC} http://localhost:$BACKEND_PORT/docs"
echo -e "${GREEN}Database:${NC} $DB_NAME (PostgreSQL)"
echo
echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"
echo

# Keep the script running and wait for user interrupt
while true; do
    sleep 1

    # Check if services are still running
    if [ ! -z "$BACKEND_PID" ] && ! kill -0 $BACKEND_PID 2>/dev/null; then
        print_error "Backend server stopped unexpectedly"
        cleanup
        exit 1
    fi

    if [ ! -z "$FRONTEND_PID" ] && ! kill -0 $FRONTEND_PID 2>/dev/null; then
        print_error "Frontend server stopped unexpectedly"
        cleanup
        exit 1
    fi
done