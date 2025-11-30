# Configuration Guide

Complete guide to configuring ATLES-ECHO.

## Configuration Files

### 1. Backend Environment (`.env`)

Located at: `backend/.env`

```env
# ============================================
# API CONFIGURATION
# ============================================
API_PORT=5001
API_HOST=0.0.0.0
API_KEY=dev-api-key-change-in-production

# ============================================
# DATA PATHS
# ============================================
DATA_DIR=../data
WATCH_PATHS=["C:\\Users\\YourName\\Documents", "C:\\Projects"]

# ============================================
# EMBEDDING MODEL
# ============================================
EMBEDDING_MODEL=spartan8806/atles-champion-embedding
EMBEDDING_DIMENSION=768
EMBEDDING_DEVICE=cpu
EMBEDDING_BATCH_SIZE=32

# ============================================
# FILE WATCHER
# ============================================
FILE_EXTENSIONS=[".py", ".md", ".txt", ".json", ".ts", ".tsx", ".js", ".jsx"]
IGNORE_PATTERNS=["*.pyc", "__pycache__", "node_modules", ".git", "venv"]

# ============================================
# FEATURE TOGGLES
# ============================================
ENABLE_SCREEN_MONITOR=true
ENABLE_KEYSTROKE_MONITOR=false
ENABLE_CLIPBOARD_MONITOR=true
ENABLE_APP_MONITOR=true

# ============================================
# SCREEN MONITOR
# ============================================
SCREEN_CAPTURE_INTERVAL=30
SCREEN_OCR_ENABLED=true
SCREEN_SAVE_SCREENSHOTS=false

# ============================================
# CLIPBOARD MONITOR
# ============================================
CLIPBOARD_CHECK_INTERVAL=2

# ============================================
# APP MONITOR
# ============================================
APP_CHECK_INTERVAL=5

# ============================================
# KEYSTROKE MONITOR
# ============================================
KEYSTROKE_BUFFER_SECONDS=5
KEYSTROKE_WHITELIST_APPS=["code.exe", "Cursor.exe", "notepad++.exe"]
```

### 2. Frontend Config (`vite.config.ts`)

Located at: `frontend/vite.config.ts`

```typescript
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: '0.0.0.0',
    proxy: {
      '/api': {
        target: 'http://localhost:5001',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://localhost:5001',
        ws: true,
      },
    },
  },
})
```

## Configuration Options

### API Settings

#### `API_PORT`
- **Default**: `5001`
- **Description**: Port for the backend API
- **Example**: `API_PORT=8080`

#### `API_HOST`
- **Default**: `0.0.0.0` (all interfaces)
- **Description**: Host to bind to
- **Options**: `0.0.0.0`, `127.0.0.1`, `localhost`

#### `API_KEY`
- **Default**: `dev-api-key-change-in-production`
- **Description**: API authentication key
- **Security**: **CHANGE THIS IN PRODUCTION!**

### Data Paths

#### `DATA_DIR`
- **Default**: `../data`
- **Description**: Where to store embeddings and metadata
- **Example**: `DATA_DIR=/var/lib/atles-echo/data`

#### `WATCH_PATHS`
- **Default**: `["d:\\.atles"]`
- **Description**: Directories to monitor for file changes
- **Format**: JSON array of paths
- **Example**:
  ```env
  WATCH_PATHS=["C:\\Projects", "C:\\Documents", "D:\\Code"]
  ```

### Embedding Configuration

#### `EMBEDDING_MODEL`
- **Default**: `spartan8806/atles-champion-embedding`
- **Description**: HuggingFace model for embeddings
- **Alternatives**:
  - `sentence-transformers/all-MiniLM-L6-v2` (384-dim, faster)
  - `sentence-transformers/all-mpnet-base-v2` (768-dim, better)

#### `EMBEDDING_DIMENSION`
- **Default**: `768`
- **Description**: Embedding vector dimension
- **Note**: Must match your model

#### `EMBEDDING_DEVICE`
- **Default**: `cpu`
- **Options**: `cpu`, `cuda`, `mps` (Mac M1/M2)
- **Example**: `EMBEDDING_DEVICE=cuda` (for NVIDIA GPU)

### File Watcher

#### `FILE_EXTENSIONS`
- **Default**: `[".py", ".md", ".txt", ".json", ".ts", ".tsx"]`
- **Description**: File types to monitor
- **Example**:
  ```env
  FILE_EXTENSIONS=[".py", ".js", ".java", ".cpp", ".h", ".md", ".rst"]
  ```

#### `IGNORE_PATTERNS`
- **Default**: `["*.pyc", "__pycache__", "node_modules", ".git"]`
- **Description**: Patterns to ignore
- **Example**:
  ```env
  IGNORE_PATTERNS=["*.pyc", "*.pyo", "node_modules", "venv", ".git", "build", "dist"]
  ```

### Monitor Toggles

#### `ENABLE_SCREEN_MONITOR`
- **Default**: `true`
- **Description**: Capture screen content via OCR
- **Privacy**: Captures text, not images (unless `SCREEN_SAVE_SCREENSHOTS=true`)

#### `ENABLE_KEYSTROKE_MONITOR`
- **Default**: `false`
- **Description**: Monitor keyboard input (buffered)
- **Privacy**: **Use with caution!** Only from whitelisted apps

#### `ENABLE_CLIPBOARD_MONITOR`
- **Default**: `true`
- **Description**: Track clipboard copies
- **Use Case**: Save code snippets, text

#### `ENABLE_APP_MONITOR`
- **Default**: `true`
- **Description**: Track application usage
- **Privacy**: Logs app name and window title

### Monitor Settings

#### Screen Monitor

```env
# Capture every 30 seconds
SCREEN_CAPTURE_INTERVAL=30

# Enable OCR text extraction
SCREEN_OCR_ENABLED=true

# Save screenshot images (requires storage!)
SCREEN_SAVE_SCREENSHOTS=false
```

#### Clipboard Monitor

```env
# Check clipboard every 2 seconds
CLIPBOARD_CHECK_INTERVAL=2
```

#### App Monitor

```env
# Check active app every 5 seconds
APP_CHECK_INTERVAL=5
```

#### Keystroke Monitor

```env
# Buffer keystrokes for 5 seconds
KEYSTROKE_BUFFER_SECONDS=5

# Only monitor these apps
KEYSTROKE_WHITELIST_APPS=["code.exe", "Cursor.exe", "notepad++.exe", "sublime_text.exe"]
```

## Advanced Configuration

### Custom Ignore Patterns

Use glob patterns:

```env
IGNORE_PATTERNS=[
  "*.pyc",           # Python bytecode
  "__pycache__",     # Python cache
  "node_modules",    # Node dependencies
  ".git",            # Git directory
  "*.min.js",        # Minified files
  "*.map",           # Source maps
  "build/**",        # Build output
  "dist/**",         # Distribution files
  ".next/**",        # Next.js build
  ".venv/**",        # Virtual environments
]
```

### Performance Tuning

#### For Low-end Systems

```env
# Use smaller model
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

# Reduce monitoring frequency
SCREEN_CAPTURE_INTERVAL=60
CLIPBOARD_CHECK_INTERVAL=5
APP_CHECK_INTERVAL=10

# Disable heavy features
SCREEN_OCR_ENABLED=false
ENABLE_KEYSTROKE_MONITOR=false
```

#### For High-end Systems

```env
# Use better model
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2

# Enable GPU
EMBEDDING_DEVICE=cuda
EMBEDDING_BATCH_SIZE=64

# More frequent monitoring
SCREEN_CAPTURE_INTERVAL=10
CLIPBOARD_CHECK_INTERVAL=1
```

### Privacy-Focused Setup

```env
# Only track files
ENABLE_SCREEN_MONITOR=false
ENABLE_KEYSTROKE_MONITOR=false
ENABLE_CLIPBOARD_MONITOR=false
ENABLE_APP_MONITOR=false

# Minimal file watching
WATCH_PATHS=["C:\\Projects\\CurrentProject"]
FILE_EXTENSIONS=[".py", ".js"]
```

### Maximum Tracking Setup

```env
# Enable everything
ENABLE_SCREEN_MONITOR=true
ENABLE_KEYSTROKE_MONITOR=true
ENABLE_CLIPBOARD_MONITOR=true
ENABLE_APP_MONITOR=true

# Frequent captures
SCREEN_CAPTURE_INTERVAL=15
CLIPBOARD_CHECK_INTERVAL=1
APP_CHECK_INTERVAL=3

# Save everything
SCREEN_SAVE_SCREENSHOTS=true
```

## Environment-Specific Configs

### Development

```env
API_KEY=dev-api-key-insecure
WATCH_PATHS=["./test_data"]
ENABLE_SCREEN_MONITOR=false
```

### Production

```env
API_KEY=your-secure-random-key-here
WATCH_PATHS=["C:\\Production\\Docs"]
ENABLE_SCREEN_MONITOR=true
SCREEN_SAVE_SCREENSHOTS=false
```

## Troubleshooting Config Issues

### "Config not loading"

1. Check `.env` is in `backend/` directory
2. Verify no syntax errors (no quotes around values except arrays)
3. Restart backend after changes

### "Invalid JSON in WATCH_PATHS"

```env
# ❌ Wrong
WATCH_PATHS=C:\Users\Me\Documents

# ✅ Correct
WATCH_PATHS=["C:\\Users\\Me\\Documents"]
```

### "Module not found"

Some features require extra dependencies:

```bash
pip install mss pytesseract pillow  # Screen monitor
pip install pynput                   # Keystroke monitor
pip install pywin32                  # Clipboard monitor (Windows)
```

---

**Next**: [Privacy & Security](../reference/PRIVACY.md)

