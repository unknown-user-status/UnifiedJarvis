#!/bin/bash
# UnifiedJarvis Deployment Script for DeployHQ

set -e  # Exit on error

echo "🚀 Starting UnifiedJarvis deployment..."

# Update system packages
echo "📦 Updating system packages..."
sudo apt-get update -y

# Install Python 3.11 and dependencies
echo "🐍 Installing Python 3.11..."
sudo apt-get install -y python3.11 python3.11-venv python3.11-dev python3-pip

# Create virtual environment
echo "🔧 Creating virtual environment..."
python3.11 -m venv venv

# Activate virtual environment
echo "✅ Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "📈 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements-deploy.txt

# Install additional deployment dependencies
echo "🌐 Installing web server dependencies..."
pip install gunicorn uvicorn

# Create necessary directories
echo "📁 Creating data directories..."
mkdir -p ~/.unifiedjarvis/memory
mkdir -p ~/.unifiedjarvis/cache
mkdir -p data

# Set permissions
echo "🔒 Setting permissions..."
chmod +x venv/bin/activate

# Copy example environment file if .env doesn't exist
if [ ! -f .env ]; then
    echo "⚙️ Creating .env file from example..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your API keys!"
fi

# Run health check
echo "🏥 Running health check..."
python -c "import unifiedjarvis; print('✅ UnifiedJarvis imported successfully')"

echo "✅ Deployment setup complete!"
echo "🎯 To start the application, run:"
echo "   source venv/bin/activate"
echo "   gunicorn unifiedjarvis.ui.web_server:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000"
