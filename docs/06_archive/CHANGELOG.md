# 📝 ATLES-ECHO Changelog

All notable changes to this project will be documented in this file.

---

## [v0.2.0] - 2025-11-30

### 🔥 Major Features

**Phase 3: Complete Activity Monitoring**

#### Added
- **Screen Monitor** - OCR text extraction from screen
  - Uses `mss` for screen capture
  - `pytesseract` for text extraction  
  - MD5 change detection
  - Optional screenshot saving
  - Configurable intervals (30s default)

- **Keystroke Monitor** - Smart keystroke logging
  - Privacy-first design with app whitelist
  - Password field exclusion
  - Smart buffering (5s timeout)
  - Sensitive keyword filtering
  - Stores meaningful text chunks, not individual keys

- **Clipboard Monitor** - Clipboard content tracking
  - Text-only monitoring
  - Code detection heuristics
  - Change detection (no duplicates)
  - 2-second polling interval

- **Application Monitor** - App usage tracking
  - Active window detection
  - Time-in-app calculation
  - App switch tracking
  - Session statistics

#### Changed
- Updated `backend/models.py` - Added Phase 3 event types
  - `EventType.SCREEN_CAPTURED`
  - `EventType.KEYSTROKE_CAPTURED`
  - `EventType.CLIPBOARD_CAPTURED`
  - `EventType.APP_CHANGED`

- Updated `backend/config.py` - Added Phase 3 settings
  - Monitor enable/disable flags
  - Interval configurations
  - Whitelist settings
  - Privacy controls

- Updated `backend/requirements.txt`
  - Added: `mss`, `pytesseract`, `pillow`
  - Added: `pynput`, `pywin32`, `psutil`

#### Fixed
- File watcher async/sync threading issue
  - Now uses `asyncio.run_coroutine_threadsafe()`
  - Properly passes event loop to watchers

- Missing `asyncio` import in `main.py`

#### Documentation
- Added `doc/architecture/PHASE3_MONITORING.md` - Complete Phase 3 docs
- Added `doc/research/PRIVACY_ANALYSIS.md` - Privacy analysis
- Added `INSTALLATION.md` - Installation guide
- Added `PHASE3_COMPLETE.md` - Phase 3 completion report
- Added `BUGFIX_FILE_WATCHER.md` - File watcher fix documentation
- Updated `README.md` - Phase 3 status
- Updated `QUICKSTART.md` - Phase 3 setup instructions

---

## [v0.1.0] - 2025-11-29

### 🎉 Initial Release

**Phase 1: MVP Complete**

#### Added
- **Core Embedding Engine**
  - ATLES Champion model integration
  - Sentence-transformers backend
  - CPU/GPU support
  - Batch processing

- **Vector Database (FAISS)**
  - Fast similarity search (<100ms for 1M embeddings)
  - Inner product (cosine) similarity
  - Persistent storage
  - ID mapping system

- **Knowledge Base (SQLite)**
  - Metadata storage
  - Full-text search
  - Relationship tracking
  - Interest profiling

- **File Watcher**
  - Real-time file monitoring
  - Configurable extensions
  - Ignore patterns
  - Change detection (MD5 hashing)

- **Idle Detector**
  - Windows idle time detection
  - Configurable thresholds
  - Background task triggering

- **REST API (FastAPI)**
  - `/api/embed` - Text embedding
  - `/api/search` - Semantic search
  - `/api/knowledge/*` - Knowledge management
  - `/api/system/*` - System status
  - WebSocket support for real-time events

- **Web UI (React + TypeScript)**
  - Dashboard with real-time stats
  - Semantic search interface
  - Settings page
  - Glass morphism design
  - Dark theme

- **Python Client Library**
  - `EchoClient` for easy integration
  - All API endpoints wrapped
  - Type hints
  - Context management

#### Documentation
- `README.md` - Project overview
- `QUICKSTART.md` - 5-minute setup guide
- `doc/architecture/OVERVIEW.md` - Architecture deep-dive
- `doc/api/API_SPEC.md` - Complete API reference
- `doc/architecture/INTEGRATION.md` - Integration examples
- `PROJECT_COMPLETE.md` - v0.1 completion summary

#### Configuration
- `backend/config.py` - Centralized configuration
- `.env` support for environment variables
- Configurable paths, intervals, thresholds

---

## [Unreleased]

### Planned for v0.3.0 (Phase 2)
- [ ] Interest profiling system
- [ ] Web scraping (whitelist-based)
- [ ] Knowledge graph visualization
- [ ] Advanced search filters
- [ ] Multi-modal embeddings

### Planned for v1.0.0 (Phase 4)
- [ ] User-requested fine-tuning
- [ ] Pattern learning engine
- [ ] Personalization layer
- [ ] Export/import capabilities
- [ ] Mobile companion app

---

## Version History

| Version | Date | Status | Highlights |
|---------|------|--------|------------|
| v0.2.0 | 2025-11-30 | ✅ Stable | Phase 3: Complete monitoring |
| v0.1.0 | 2025-11-29 | ✅ Stable | Phase 1: MVP release |

---

## Migration Guides

### v0.1.0 → v0.2.0

**Breaking Changes:** None

**New Dependencies:**
```bash
pip install mss pytesseract pillow pynput pywin32 psutil
```

**New Configuration:**
```python
# Add to config.py or .env
ENABLE_SCREEN_MONITOR=True
ENABLE_KEYSTROKE_MONITOR=True
ENABLE_CLIPBOARD_MONITOR=True
ENABLE_APP_MONITOR=True
```

**Database:** Backward compatible, no migration needed

**API:** Fully backward compatible, new endpoints added

---

## Contributors

- **Conner** - Creator & Lead Developer
- **Claude (Anthropic)** - AI Pair Programmer

---

## License

Private project - All rights reserved

---

**Last Updated:** November 30, 2025  
**Current Version:** v0.2.0

