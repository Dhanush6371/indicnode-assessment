#!/bin/bash

echo "🚀 Secure RAG System - Complete Setup"
echo "======================================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python
echo -e "\n${YELLOW}Checking Python...${NC}"
if ! command -v python &> /dev/null; then
    echo -e "${RED}❌ Python not found. Please install Python 3.11+${NC}"
    exit 1
fi
PYTHON_VERSION=$(python --version)
echo -e "${GREEN}✓ Found $PYTHON_VERSION${NC}"

# Check Node
echo -e "\n${YELLOW}Checking Node.js...${NC}"
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not found. Please install Node.js 18+${NC}"
    exit 1
fi
NODE_VERSION=$(node --version)
echo -e "${GREEN}✓ Found Node.js $NODE_VERSION${NC}"

# Create virtual environment
echo -e "\n${YELLOW}Creating Python virtual environment...${NC}"
python -m venv venv
source venv/Scripts/activate
echo -e "${GREEN}✓ Virtual environment created${NC}"

# Install backend dependencies
echo -e "\n${YELLOW}Installing backend dependencies...${NC}"
cd backend
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Backend dependencies installed${NC}"

# Setup environment file
if [ ! -f ".env" ]; then
    echo -e "\n${YELLOW}Setting up environment file...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file${NC}"
    echo -e "${YELLOW}⚠️  Please edit backend/.env and add your OPENAI_API_KEY${NC}"
    read -p "Press Enter after you've added your API key..."
fi

cd ..

# Build vector index
echo -e "\n${YELLOW}Building vector index...${NC}"
python -m backend.scripts.ingest
echo -e "${GREEN}✓ Vector index built${NC}"

# Install frontend dependencies
echo -e "\n${YELLOW}Installing frontend dependencies...${NC}"
cd frontend
npm install
cd ..
echo -e "${GREEN}✓ Frontend dependencies installed${NC}"

# Create startup instructions
echo -e "\n${GREEN}======================================"
echo "✅ Setup Complete!"
echo "======================================${NC}"
echo ""
echo "To start the system:"
echo ""
echo "Terminal 1 (Backend):"
echo "  source venv/Scripts/activate"
echo "  uvicorn backend.app:app --reload"
echo ""
echo "Terminal 2 (Frontend):"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo "Then open: http://localhost:3000"
echo ""
echo -e "${YELLOW}📚 Documentation:${NC}"
echo "  - QUICK_START.md - Get running in 5 minutes"
echo "  - README.md - Full documentation"
echo "  - ARCHITECTURE.md - Design decisions"
echo ""
