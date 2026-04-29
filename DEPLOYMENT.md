# DeployHQ Configuration for UnifiedJarvis

## Server Requirements
- Python 3.11+
- 1GB RAM minimum
- 10GB storage minimum
- Ubuntu 20.04+ or similar Linux distribution

## Environment Variables
```
GEMINI_API_KEY=your_gemini_api_key
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
OLLAMA_BASE_URL=http://localhost:11434
PORT=8000
HOST=0.0.0.0
```

## Deployment Commands

### Setup Commands
```bash
# Update system
sudo apt-get update

# Install Python 3.11+
sudo apt-get install python3.11 python3.11-venv python3-pip

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### Install Dependencies
```bash
# Install project dependencies
pip install -e .

# Install additional deployment dependencies
pip install gunicorn uvicorn
```

### Application Commands
```bash
# Run the application
gunicorn unifiedjarvis.ui.web_server:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

## Database/Storage
- No database required (uses JSON file storage)
- Memory files stored in: `~/.unifiedjarvis/memory/`
- Config files in: `config/`

## Web Server Configuration
- Framework: FastAPI
- Server: Gunicorn + Uvicorn workers
- Default Port: 8000
- Workers: 4 (adjust based on server RAM)

## Health Check
- Endpoint: `http://your-domain.com/api/health`
- Expected response: `{"status":"ok","version":"0.4.0"}`
