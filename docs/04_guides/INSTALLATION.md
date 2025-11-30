# 📦 ATLES-ECHO Installation Guide

**Version:** v0.2.0  
**Last Updated:** November 30, 2025

---

## 🎯 Quick Start (5 Minutes)

### Prerequisites
- **Python 3.11+**
- **Node.js 18+**
- **Windows 10/11** (for full Phase 3 features)
- **8GB+ RAM**

---

## 🚀 Installation Methods

### Method 1: Automated (Recommended)

```bash
cd d:\.atles\atles-echo
.\start_echo.bat
```

This will:
1. Create Python virtual environment
2. Install dependencies
3. Start backend server
4. Start frontend dev server

**Access:** http://localhost:3000

---

### Method 2: Manual Installation

#### Step 1: Backend Setup

```bash
cd d:\.atles\atles-echo\backend

# Create virtual environment
python -m venv venv

# Activate
venv\Scripts\activate

# Install core dependencies (Phase 1)
pip install -r requirements-core.txt

# Install Phase 3 dependencies (optional but recommended)
pip install mss pytesseract pillow pynput pywin32 psutil

# Start backend
uvicorn main:app --reload
```

**Backend running:** http://localhost:8000

#### Step 2: Frontend Setup

```bash
# In new terminal
cd d:\.atles\atles-echo\frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

**Frontend running:** http://localhost:3000

---

## 🔧 Phase 3 Setup (Complete Monitoring)

Phase 3 requires additional dependencies for screen/keystroke/clipboard monitoring.

### Required Dependencies

**Python Packages:**
```bash
pip install mss pytesseract pillow pynput pywin32 psutil
```

**Tesseract OCR:**
1. Download installer: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer (default location: `C:\Program Files\Tesseract-OCR\`)
3. Add to PATH or configure:

```python
# If not in PATH, add to config.py
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### Verify Installation

```bash
# Check Tesseract
tesseract --version

# Should show: tesseract v5.x.x
```

---

## 📋 Requirements Files

### Core Requirements (Phase 1)

Create `backend/requirements-core.txt`:
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
sentence-transformers==2.2.2
torch==2.1.0
faiss-cpu==1.7.4
aiosqlite==0.19.0
sqlalchemy==2.0.23
watchdog==3.0.0
httpx==0.25.1
websockets==12.0
python-multipart==0.0.6
python-dotenv==1.0.0
loguru==0.7.2
tenacity==8.2.3
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
cryptography==41.0.7
```

### Phase 3 Requirements

Additional dependencies in `requirements.txt`:
```txt
mss==9.0.1
pytesseract==0.3.10
pillow==10.1.0
pynput==1.7.6
pywin32==306
psutil==5.9.6
```

---

## 🎨 Frontend Dependencies

`frontend/package.json`:
```json
{
  "dependencies": {
    "@tanstack/react-query": "^5.8.4",
    "axios": "^1.6.2",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "recharts": "^2.10.3",
    "lucide-react": "^0.294.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.42",
    "@types/react-dom": "^18.2.17",
    "@vitejs/plugin-react": "^4.2.1",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32",
    "tailwindcss": "^3.3.6",
    "typescript": "^5.3.3",
    "vite": "^5.0.7"
  }
}
```

---

## ⚙️ Configuration

### Environment Variables

Create `backend/.env`:
```env
# API
API_KEY=your-secret-api-key-here
API_PORT=8000

# Embedding
EMBEDDING_MODEL=spartan8806/atles-champion-embedding
EMBEDDING_DEVICE=cpu  # or "cuda"

# File Watching
WATCH_PATHS=["d:\\.atles"]
WATCH_EXTENSIONS=[".py",".md",".txt",".json",".ts",".tsx"]

# Phase 3 (Optional)
ENABLE_SCREEN_MONITOR=True
ENABLE_KEYSTROKE_MONITOR=True
ENABLE_CLIPBOARD_MONITOR=True
ENABLE_APP_MONITOR=True

# Privacy
ENCRYPT_AT_REST=False
```

---

## 🐛 Troubleshooting

### Backend Won't Start

**Error:** `ModuleNotFoundError: No module named 'fastapi'`  
**Fix:** 
```bash
cd backend
venv\Scripts\activate
pip install -r requirements.txt
```

**Error:** `RuntimeError: no running event loop`  
**Fix:** Already fixed in v0.2.0, update your code

### Frontend Won't Start

**Error:** `Cannot find module`  
**Fix:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Phase 3 Not Working

**Error:** `Screen monitoring requires: pip install mss pytesseract pillow`  
**Fix:**
```bash
pip install mss pytesseract pillow
```

**Error:** `pytesseract.TesseractNotFoundError`  
**Fix:** Install Tesseract OCR from link above

**Error:** `Keystroke monitoring requires: pip install pynput`  
**Fix:**
```bash
pip install pynput pywin32 psutil
```

### GPU Support

**To use GPU for faster embeddings:**

1. Uninstall CPU version:
```bash
pip uninstall faiss-cpu
```

2. Install GPU version:
```bash
pip install faiss-gpu
```

3. Update config:
```python
EMBEDDING_DEVICE = "cuda"
```

**Speed improvement:** 4-5x faster (50 → 200 embeddings/sec)

---

## 🔒 Security Setup

### 1. Change API Key

Edit `backend/.env`:
```env
API_KEY=your-very-secure-random-key-here
```

### 2. Enable Encryption

```env
ENCRYPT_AT_REST=True
ENCRYPTION_KEY=your-32-byte-encryption-key
```

### 3. Firewall Rules

Block external access (localhost only):
```bash
# Windows Firewall
netsh advfirewall firewall add rule name="ECHO Backend" dir=in action=block protocol=TCP localport=8000 remoteip=!127.0.0.1
```

---

## 📊 Verify Installation

### 1. Check Backend Health

```bash
curl http://localhost:8000/api/system/health
```

Expected:
```json
{
  "status": "healthy",
  "components": {
    "embedding_engine": "healthy",
    "vector_db": "healthy",
    "knowledge_db": "healthy",
    "watchers": "healthy"
  }
}
```

### 2. Check Frontend

Visit: http://localhost:3000

Should see:
- ✅ Dashboard loading
- ✅ System stats visible
- ✅ All components green

### 3. Test Phase 3

Check backend logs for:
```
INFO: Screen monitor started
INFO: Keystroke monitor started
INFO: Clipboard monitor started
INFO: Application monitor started
```

---

## 🎯 Post-Installation

### 1. Add Test Knowledge

```bash
cd d:\.atles\atles-echo
python test_add_knowledge.py
```

### 2. Test Search

1. Go to http://localhost:3000/search
2. Search: `"embedding model"`
3. Should find ATLES Champion info

### 3. Check Data

```bash
python check_data.py
```

Shows:
- Total knowledge items
- By source type
- Recent captures

---

## 🔄 Updating

### Update Backend

```bash
cd backend
git pull  # or download new version
pip install -r requirements.txt --upgrade
```

### Update Frontend

```bash
cd frontend
git pull
npm install
```

### Restart

```bash
cd d:\.atles\atles-echo
.\start_echo.bat
```

---

## 🗑️ Uninstallation

### Remove ECHO

```bash
# Stop servers (CTRL+C in terminals)

# Delete directory
rd /s /q "d:\.atles\atles-echo"
```

### Clean Data

```bash
# Backup first (optional)
xcopy "d:\.atles\atles-echo\data" "d:\.atles\echo_backup\" /E /I

# Delete
rd /s /q "d:\.atles\atles-echo\data"
```

---

## 📚 Next Steps

1. ✅ Installation complete
2. 📖 Read [Quick Start Guide](QUICKSTART.md)
3. 🧪 Run test scripts
4. 🔍 Try semantic search
5. ⚙️ Configure Phase 3 monitors
6. 🔌 Integrate with ATLES/Phoenix/SENTINEL

---

**Need Help?**
- Check logs: `data/logs/echo.log`
- Review docs: `doc/` folder
- Check [Troubleshooting](#troubleshooting) section

**Installation complete! Welcome to ECHO!** 🎉

