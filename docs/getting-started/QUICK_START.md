# Quick Start Guide

Get up and running with ATLES-ECHO in 5 minutes!

## 🚀 Fastest Setup

### 1. Prerequisites Check

```bash
python --version    # Need 3.11+
node --version      # Need 18+
tesseract --version # Need 5.0+
```

### 2. Clone & Install

```bash
# Clone
git clone https://github.com/yourusername/atles-echo.git
cd atles-echo

# Backend
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Frontend  
cd ../frontend
npm install
```

### 3. Run

```bash
# Use the startup script
.\start_echo.bat  # Windows
# or
./start_echo.sh   # macOS/Linux
```

### 4. Open Dashboard

Visit: `http://localhost:3000`

## 📊 First Steps

### 1. Check System Health

The dashboard shows:
- ✅ Embedding Engine status
- ✅ Vector DB status  
- ✅ File watcher status
- ✅ Monitor statuses

### 2. Start Working

ATLES-ECHO automatically tracks:
- Files you edit
- Apps you use
- Text you copy
- Screen content (if enabled)

### 3. Search Your Data

Click **Search** in the sidebar:

```
Query: "react component I wrote yesterday"
```

ECHO finds semantically similar content!

### 4. Browse Your Memory

Click **Browse** to see all captured data:
- Filter by source type
- See timestamps
- View content

### 5. Generate Reports

```bash
curl -X POST http://localhost:5001/api/reports/generate?report_type=daily \
  -H "X-API-Key: dev-api-key-change-in-production"
```

Reports saved to: `reports/`

## 🎯 Common Use Cases

### For Developers

**Track code changes:**
```env
# .env
WATCH_PATHS=["C:\\Projects", "C:\\Code"]
```

**Search code snippets:**
```
"error handling function with try catch"
"axios request with authentication header"
```

### For Writers

**Monitor documents:**
```env
WATCH_PATHS=["C:\\Documents\\Writing", "C:\\Drafts"]
```

**Find research:**
```
"article about climate change I read last week"
```

### For Researchers

**Track everything:**
```env
ENABLE_SCREEN_MONITOR=true
ENABLE_CLIPBOARD_MONITOR=true
```

**Search notes:**
```
"paper citation about machine learning transformers"
```

## ⚙️ Essential Configuration

### Privacy First

Edit `backend/config.py`:

```python
# Disable what you don't need
ENABLE_SCREEN_MONITOR = False
ENABLE_KEYSTROKE_MONITOR = False
ENABLE_CLIPBOARD_MONITOR = True
ENABLE_APP_MONITOR = True
```

### Choose What to Watch

```python
WATCH_PATHS = [
    "C:\\Users\\YourName\\Documents",
    "C:\\Projects",
]

IGNORE_PATTERNS = [
    "node_modules",
    ".git",
    "*.pyc",
    "__pycache__",
]
```

### Adjust Monitoring Frequency

```python
# How often to capture screen (seconds)
SCREEN_CAPTURE_INTERVAL = 30

# How often to check clipboard (seconds)
CLIPBOARD_CHECK_INTERVAL = 2

# How often to check active app (seconds)
APP_CHECK_INTERVAL = 5
```

## 🔍 Tips & Tricks

### 1. Semantic Search Tips

Good queries:
- ✅ "API endpoint for user authentication"
- ✅ "markdown table formatting example"
- ✅ "bug fix I did yesterday afternoon"

Poor queries:
- ❌ "code" (too vague)
- ❌ "the thing" (not specific)

### 2. Optimize Storage

```python
# Limit file extensions
FILE_EXTENSIONS = ['.py', '.js', '.ts', '.md', '.txt']

# Ignore large directories
IGNORE_PATTERNS = ['node_modules', 'venv', 'build', 'dist']
```

### 3. Auto-Reports

ECHO generates daily summaries automatically!

Check: `reports/ECHO_Report_DailySummary_YYYYMMDD_HHMMSS.md`

### 4. Backup Your Memory

```bash
# Simple backup
cp -r data/ backup/data_$(date +%Y%m%d)/

# Or automated (cron/Task Scheduler)
0 2 * * * cp -r /path/to/atles-echo/data/ /backups/atles-$(date +%Y%m%d)/
```

## 🐛 Common Issues

**"No data captured"**
- Check file watcher paths in `.env`
- Ensure files you edit match `FILE_EXTENSIONS`

**"Search returns nothing"**
- Wait a few minutes for embeddings to generate
- Check `data/embeddings/main.faiss` exists

**"High CPU usage"**
- Increase monitor intervals
- Disable screen OCR: `SCREEN_OCR_ENABLED=false`

**"Frontend won't load"**
- Backend running? Check `http://localhost:5001/api/system/health`
- Check browser console for errors

## 📚 Next Steps

- [Configuration Guide](CONFIGURATION.md) - Deep dive into settings
- [API Documentation](../reference/API.md) - Use the REST API
- [Architecture](../reference/ARCHITECTURE.md) - How it works
- [Privacy Guide](../reference/PRIVACY.md) - Understand data collection

---

**Happy tracking!** 🧠✨

