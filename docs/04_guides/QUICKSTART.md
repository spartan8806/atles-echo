# 🚀 ATLES-ECHO Quick Start Guide

Get your semantic digital twin up and running in minutes!

---

## ⚡ Quick Start (Windows)

### Option 1: Automated Startup (Recommended)

```bash
# Just run the startup script!
cd d:\.atles\atles-echo
.\start_echo.bat
```

This will:
1. Create Python virtual environment (if needed)
2. Install dependencies (if needed)
3. Start backend server (port 8000)
4. Install Node modules (if needed)
5. Start frontend dev server (port 3000)

**Access:**
- **Frontend UI:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

---

### Option 2: Manual Startup

#### Backend

```bash
# 1. Create and activate virtual environment
cd backend
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start server
uvicorn main:app --reload

# Backend running on http://localhost:8000
```

#### Frontend

```bash
# In a new terminal
cd frontend

# 1. Install dependencies
npm install

# 2. Start dev server
npm run dev

# Frontend running on http://localhost:3000
```

---

## 🎯 First Steps

### 1. Check System Health

Visit http://localhost:3000 and you should see:
- ✅ Dashboard with system stats
- ✅ All components showing "healthy"
- ✅ Real-time event stream

### 2. Test Semantic Search

1. Click **"Search"** in sidebar
2. Try searching: `"transformer architecture"`
3. See semantic results (even if exact text isn't present!)

### 3. Store Knowledge

```python
from core.echo_client import EchoClient

echo = EchoClient()

# Store some knowledge
echo.store_knowledge(
    content="ATLES Champion is a top-10 embedding model trained on H200 GPU",
    source_type="manual",
    metadata={"category": "ai-models"}
)

# Search for it
results = echo.search("best embedding models")
# Will find the stored knowledge by semantic meaning!
```

### 4. Watch Files

ECHO automatically watches `d:\.atles` by default. Try:
1. Edit a Python or Markdown file in your ATLES directory
2. Save it
3. Watch the **Dashboard** update with file change events!

---

## 🧪 Test the API

### Using Python

```python
from core.echo_client import EchoClient

echo = EchoClient()

# Generate embedding
embedding = echo.embed("Hello, ECHO!")
print(f"Embedding dimension: {len(embedding)}")  # 768

# Search
results = echo.search("machine learning", limit=5)
for result in results:
    print(f"{result['similarity']:.2f}: {result['content'][:100]}")

# Get context
context = echo.get_context("How does ATLES work?", max_results=3)
for item in context:
    print(f"{item['source']}: {item['content'][:100]}")
```

### Using HTTP

```bash
# Search
curl -X GET "http://localhost:8000/api/search?q=embedding&limit=5" \
  -H "X-API-Key: dev-api-key-change-in-production"

# Embed text
curl -X POST "http://localhost:8000/api/embed" \
  -H "X-API-Key: dev-api-key-change-in-production" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello ECHO", "normalize": true}'
```

---

## 🔧 Configuration

Edit `backend/config.py` or create `.env` file:

```env
# API Settings
API_KEY=your-secret-api-key-here

# Embedding Model
EMBEDDING_MODEL=spartan8806/atles-champion-embedding
EMBEDDING_DEVICE=cpu  # or "cuda" if you have GPU

# File Watching
WATCH_PATHS=["d:\\.atles", "d:\\projects"]
WATCH_EXTENSIONS=[".py", ".md", ".txt"]

# Idle Detection
IDLE_THRESHOLD_SECONDS=300  # 5 minutes
```

---

## 🎨 Web UI Tour

### Dashboard
- **System Health**: Real-time status of all components
- **Stats**: Embeddings, knowledge items, performance metrics
- **Recent Events**: Live feed of file changes, searches, etc.
- **Storage**: Database and index size tracking

### Search
- **Semantic Search**: Find content by meaning, not exact text
- **Similarity Highlighting**: See how well each result matches
- **Source Filtering**: Filter by file, web, conversation, etc.

### Settings
- **File Watching**: Configure paths and extensions to watch
- **Web Scraping**: Whitelist domains for scraping
- **Privacy**: Encryption, data deletion, local-only mode
- **Model**: Embedding model settings

---

## 🔌 Integrate with ATLES

```python
# In your ATLES system
from core.echo_client import EchoClient

class AtlesWithEcho:
    def __init__(self):
        self.echo = EchoClient()
        self.llm = YourLLM()
    
    async def respond(self, user_message: str):
        # Get relevant context from ECHO
        context = self.echo.get_context(user_message, max_results=5)
        
        # Build context string
        context_str = "\n\n".join([
            f"From {c['source']}:\n{c['content']}"
            for c in context
        ])
        
        # Generate response with context
        response = await self.llm.generate(
            user_message,
            system_prompt=f"Relevant context:\n\n{context_str}"
        )
        
        # Store conversation in ECHO
        self.echo.store_knowledge(
            f"User: {user_message}\nATLES: {response}",
            source_type="conversation"
        )
        
        return response
```

---

## 🐛 Troubleshooting

### Backend won't start

```bash
# Check Python version (need 3.11+)
python --version

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Frontend won't start

```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### "Model download failed"

ECHO will automatically download the ATLES Champion model on first run. This takes ~300MB. Ensure you have:
- Stable internet connection
- ~1GB free disk space

### File watching not working

Check `backend/config.py`:
```python
WATCH_PATHS = ["d:\\.atles"]  # Use double backslashes on Windows
```

---

## 📊 Performance Tips

### Use GPU for Faster Embedding

```python
# In config.py or .env
EMBEDDING_DEVICE = "cuda"  # Requires NVIDIA GPU + CUDA
```

Speed improvement: **4-5x faster** (50 → 200 embeddings/sec)

### Batch Operations

```python
# Bad: 100 API calls
for text in texts:
    echo.embed(text)

# Good: 1 API call
echo.embed_batch(texts)
```

### Cache Frequent Queries

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_search(query: str):
    return echo.search(query)
```

---

## 🎯 Next Steps

1. ✅ **Run Quick Start** - Get ECHO running
2. ✅ **Test API** - Try example code
3. ✅ **Explore Web UI** - Tour the dashboard
4. 📖 **Read Architecture** - Understand how it works
5. 🔌 **Integrate** - Connect ATLES/Phoenix/SENTINEL
6. ⚙️ **Customize** - Tweak settings for your needs

---

## 📚 Documentation

- [Architecture Overview](doc/architecture/OVERVIEW.md)
- [API Specification](doc/api/API_SPEC.md)
- [Integration Guide](doc/architecture/INTEGRATION.md)
- [Development Guide](README.md)

---

**Need Help?** Check the logs:
- Backend: `data/logs/echo.log`
- Frontend: Browser console

**Have Questions?** ECHO is ready to become your semantic digital twin! 🧬

