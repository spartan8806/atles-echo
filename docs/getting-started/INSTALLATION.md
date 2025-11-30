# Installation Guide

Complete installation instructions for ATLES-ECHO.

## Prerequisites

### Required Software

1. **Python 3.11+**
   ```bash
   python --version  # Should be 3.11 or higher
   ```

2. **Node.js 18+**
   ```bash
   node --version  # Should be 18 or higher
   npm --version
   ```

3. **Tesseract OCR** (for screen text extraction)
   
   **Windows:**
   ```bash
   # Download from: https://github.com/UB-Mannheim/tesseract/wiki
   # Or use chocolatey:
   choco install tesseract
   ```
   
   **macOS:**
   ```bash
   brew install tesseract
   ```
   
   **Linux:**
   ```bash
   sudo apt-get install tesseract-ocr
   ```

### System Requirements

- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 10GB free space (for embeddings and data)
- **OS**: Windows 10+, macOS 10.15+, or Linux

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/atles-echo.git
cd atles-echo
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install
```

### 4. Configuration

Create `backend/.env`:

```env
# API Configuration
API_PORT=5001
API_HOST=0.0.0.0
API_KEY=dev-api-key-change-in-production

# Data Configuration
DATA_DIR=../data
WATCH_PATHS=["C:\\Users\\YourName\\Documents", "C:\\Users\\YourName\\Projects"]

# Model Configuration
EMBEDDING_MODEL=spartan8806/atles-champion-embedding
EMBEDDING_DIMENSION=768
EMBEDDING_DEVICE=cpu

# Feature Toggles
ENABLE_SCREEN_MONITOR=true
ENABLE_KEYSTROKE_MONITOR=false
ENABLE_CLIPBOARD_MONITOR=true
ENABLE_APP_MONITOR=true

# Screen Monitor Settings
SCREEN_CAPTURE_INTERVAL=30
SCREEN_OCR_ENABLED=true

# Clipboard Monitor Settings
CLIPBOARD_CHECK_INTERVAL=2

# App Monitor Settings
APP_CHECK_INTERVAL=5
```

### 5. Initial Data Directory Setup

```bash
# Create data directories
mkdir -p data/embeddings
mkdir -p data/metadata
mkdir -p reports
```

### 6. Test Installation

```bash
# Test backend
cd backend
python -c "from core.embedding_engine import get_engine; print('✅ Backend OK')"

# Test frontend
cd ../frontend
npm run build
echo "✅ Frontend OK"
```

## First Run

### Start ATLES-ECHO

**Option 1: Using startup script**

```bash
# Windows
start_echo.bat

# macOS/Linux
chmod +x start_echo.sh
./start_echo.sh
```

**Option 2: Manual start**

Terminal 1 (Backend):
```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 5001
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

### Access the Dashboard

Open your browser to: `http://localhost:3000`

You should see:
- System health indicators
- Empty stats (no data yet)
- Dashboard ready to track

## Troubleshooting

### "Module not found" errors

```bash
# Re-install backend dependencies
cd backend
pip install -r requirements.txt --force-reinstall
```

### "Tesseract not found"

```bash
# Windows - Add to PATH or specify in config:
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

### Port already in use

```bash
# Change ports in .env:
API_PORT=5002  # or any available port
```

### Frontend won't start

```bash
# Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
```

## Next Steps

- [Configuration Guide](CONFIGURATION.md) - Customize ATLES-ECHO
- [Quick Start Tutorial](QUICK_START.md) - Learn the basics
- [Privacy Settings](../reference/PRIVACY.md) - Configure what gets monitored

## Updating

```bash
# Pull latest changes
git pull origin main

# Update backend
cd backend
pip install -r requirements.txt --upgrade

# Update frontend
cd ../frontend
npm install
```

---

**Need help?** Check the [FAQ](../guides/FAQ.md) or [open an issue](https://github.com/yourusername/atles-echo/issues).

