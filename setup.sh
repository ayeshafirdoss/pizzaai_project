#!/bin/bash

# Setup script for Pizza AI project

echo "🍕 Setting up Pizza AI project..."

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "Python 3 is required"; exit 1; }

# Check Node.js version
echo "Checking Node.js version..."
node --version || { echo "Node.js is required"; exit 1; }

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv || { echo "Failed to create virtual environment"; exit 1; }

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt || { echo "Failed to install Python dependencies"; exit 1; }

# Install Node.js dependencies
echo "Installing Node.js dependencies..."
npm install || { echo "Failed to install Node.js dependencies"; exit 1; }

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << EOF
OPENAI_API_KEY=your_openai_api_key_here
PIZZA_API_URL=http://localhost:8000
MCP_SERVER_PORT=3000
AGENT_TEMPERATURE=0.7
AGENT_MODEL=gpt-4
EOF
    echo "⚠️  Please edit .env and add your OpenAI API key"
else
    echo ".env file already exists"
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p mcp-server
mkdir -p docs
mkdir -p tests

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your OPENAI_API_KEY"
echo "2. Start the backend: python backend/pizza_api.py"
echo "3. Run the demo: python demo.py"

