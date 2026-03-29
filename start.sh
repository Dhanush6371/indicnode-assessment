#!/bin/bash

echo "🚀 Starting Secure RAG System..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
source venv/Scripts/activate

# Install backend dependencies
echo "Installing backend dependencies..."
cd backend
pip install -q -r requirements.txt
cd ..

# Check if .env exists
if [ ! -f "backend/.env" ]; then
    echo "⚠️  Warning: backend/.env not found"
    echo "Please copy backend/.env.example to backend/.env and add your OPENAI_API_KEY"
    exit 1
fi

# Check if index exists
if [ ! -d "backend/data/processed/faiss_index" ]; then
    echo "Building vector index..."
    python -m backend.scripts.ingest
fi

# Start backend in background
echo "Starting backend server..."
uvicorn backend.app:app --reload &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Install frontend dependencies
echo "Installing frontend dependencies..."
cd frontend
if [ ! -d "node_modules" ]; then
    npm install
fi

# Start frontend
echo "Starting frontend server..."
npm run dev

# Cleanup on exit
trap "kill $BACKEND_PID" EXIT
