# BUGFIX: Dashboard & WebSocket Issues

## Problems Identified

### 1. WebSocket Connection Failed (Code 1006)
**Issue**: Frontend WebSocket was connecting to wrong URL
- Was: `ws://localhost:3000/ws/events` (frontend port)
- Should be: `ws://localhost:8000/ws/events` (backend port)

**Fix**: Updated `frontend/src/lib/websocket.ts` line 15
```typescript
const wsUrl = `${protocol}//localhost:8000/ws/events`;
```

### 2. File Watcher Flooding Terminal
**Issue**: File watcher processing ALL files in `d:\.atles`, including:
- `mteb_results_repo` (thousands of JSON files)
- `.venv` / `site-packages` (Python virtual environments)
- Already has deduplication via file hashing (working correctly)

**Fix 1**: Improved ignore pattern matching in `watchers/file_watcher.py`
- Now properly detects directory names in paths
- Case-insensitive matching
- Better wildcard handling

**Fix 2**: Expanded `IGNORE_PATTERNS` in `backend/config.py`
```python
IGNORE_PATTERNS: List[str] = [
    "*.pyc", "__pycache__", "node_modules", ".git", 
    "mteb_results_repo", "mteb", "*.db", "*.faiss", 
    ".venv", "venv", "env", "dist", "build", "site-packages",
    ".pytest_cache", ".mypy_cache", "__pypackages__"
]
```

### 3. Dashboard Not Updating
**Root Cause**: WebSocket not connecting, so events never reach frontend

**Expected Flow**:
1. Backend monitors (screen, clipboard, keystroke, app) capture data ✅
2. Backend stores to knowledge base ✅
3. Backend broadcasts WebSocket events ❓ (need to verify)
4. Frontend receives events ❌ (was failing, should be fixed now)
5. Dashboard updates UI ❌ (pending WebSocket fix)

## Testing Status

**Backend**: ✅ Running, capturing data, storing embeddings
**Frontend**: ✅ Running on port 3000
**WebSocket**: ⏳ Fixed in code, needs backend reload to test

## Next Steps

1. Backend will auto-reload with new config (uvicorn --reload)
2. Verify WebSocket connects successfully
3. Verify events flow to frontend
4. Verify dashboard shows:
   - Total Embeddings: ~950+
   - Knowledge Items: ~950+
   - Recent Events: screen/clipboard/app/keystroke

## Why Option 1 (Fix) vs Option 2 (Rebuild)

**Chose Option 1** because:
- Issues are isolated and fixable (URL typo, missing ignore patterns)
- Core architecture is sound
- File watcher already has deduplication
- Only need configuration tweaks
- Faster than rebuild

## Files Modified

1. `frontend/src/lib/websocket.ts` - Fixed WebSocket URL
2. `watchers/file_watcher.py` - Improved ignore pattern matching
3. `backend/config.py` - Expanded ignore patterns

