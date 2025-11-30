# ATLES-ECHO Data Structure

This document explains what data ATLES-ECHO stores and where.

## 📁 Data Directory Structure

```
data/
├── embeddings/
│   ├── main.faiss          # Vector index (your semantic memory)
│   └── metadata.json       # Embedding metadata
├── metadata/
│   └── knowledge.db        # SQLite database (relationships, timestamps)
└── screenshots/            # Optional screen captures (if enabled)
```

## 🔒 Privacy-First Design

**ALL DATA STAYS LOCAL** - Nothing is uploaded to any cloud service unless you explicitly configure it.

### What Gets Stored

1. **File Content** (when files change)
   - File path
   - Content snippet
   - Timestamp
   - Embedding vector (768-dim)

2. **Screen Text** (if enabled)
   - OCR-extracted text
   - Active application name
   - Timestamp
   - Embedding vector

3. **Clipboard** (if enabled)
   - Copied text
   - Whether it's code
   - Timestamp
   - Embedding vector

4. **Keystroke Buffers** (if enabled, privacy-focused)
   - **Only from whitelisted apps** (configurable)
   - Buffered text (not individual keystrokes)
   - Cleared after processing
   - Never stores passwords or sensitive input

5. **Application Usage** (if enabled)
   - Application name (e.g., "chrome.exe", "Cursor.exe")
   - Window title (e.g., "dashboard.tsx - Cursor")
   - Switch timestamp
   - Duration

### What's NOT Stored

❌ Individual keystrokes  
❌ Screenshots (unless you enable it)  
❌ Audio/video  
❌ Network traffic  
❌ System passwords  
❌ Browser cookies/sessions  
❌ Email content (unless you monitor email directories)  

## 🗄️ Database Schema

### Knowledge Items (SQLite)

```sql
CREATE TABLE knowledge (
    id TEXT PRIMARY KEY,
    content TEXT,
    source_type TEXT,      -- 'file', 'screen', 'clipboard', 'keystroke', 'app_usage'
    source_path TEXT,
    metadata TEXT,         -- JSON blob
    embedding_id TEXT,     -- Reference to FAISS index
    created_at TIMESTAMP,
    last_accessed TIMESTAMP
);
```

### Embeddings (FAISS)

- **Dimension**: 768
- **Index Type**: FlatIP (Inner Product / Cosine Similarity)
- **Size**: ~3KB per embedding

## 📊 Storage Estimates

Based on typical usage:

| Activity | Items/Day | Storage/Day |
|----------|-----------|-------------|
| File edits | 50-200 | ~500KB |
| Screen captures | 100-500 | ~2-5MB |
| Clipboard | 20-100 | ~100KB |
| App switches | 100-500 | ~50KB |
| **Total** | **~300-1300** | **~3-6MB/day** |

### Long-term Storage

- **1 week**: ~20-40 MB
- **1 month**: ~90-180 MB
- **1 year**: ~1-2 GB

*These are estimates. Actual size depends on your usage patterns.*

## 🧹 Data Cleanup

### Automatic Cleanup
ATLES-ECHO does **not** automatically delete old data. Your memory grows indefinitely.

### Manual Cleanup

**Delete all data:**
```bash
# WARNING: This deletes everything!
rm -rf data/
```

**Delete old data (older than 30 days):**
```python
# Run in backend directory
from core.knowledge_base import KnowledgeBase
from datetime import datetime, timedelta

kb = KnowledgeBase()
cutoff = datetime.now() - timedelta(days=30)
# kb.delete_before(cutoff)  # You'd need to implement this
```

**Clean specific data types:**
```python
# Delete all screen captures
kb.delete_by_source_type('screen')

# Delete all clipboard data
kb.delete_by_source_type('clipboard')
```

## 🔐 Data Security

### Encryption
By default, data is **not encrypted at rest**. If you need encryption:

1. Use full-disk encryption (BitLocker, FileVault, LUKS)
2. Store the `data/` directory on an encrypted volume
3. Implement application-level encryption (requires code changes)

### Access Control
- ATLES-ECHO runs as **your user**
- Data files inherit your OS permissions
- API requires authentication (API key)

### Backups
To backup your ATLES-ECHO memory:

```bash
# Simple backup
cp -r data/ data_backup_$(date +%Y%m%d)/

# Or use your preferred backup tool
tar -czf atles-backup.tar.gz data/
```

## 🔄 Data Export

### Export to JSON
```bash
# Export all knowledge items
curl http://localhost:5001/api/knowledge/export > my_knowledge.json
```

### Export to CSV
```python
import sqlite3
import csv

conn = sqlite3.connect('data/metadata/knowledge.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM knowledge")

with open('export.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow([desc[0] for desc in cursor.description])
    writer.writerows(cursor.fetchall())
```

## ⚠️ Privacy Considerations

### Before Sharing Your Machine
If you need to share your machine or have someone work on it:

1. **Stop ATLES-ECHO**
2. **Lock the data directory** (or move it)
3. **Clear sensitive data** if needed

### Before Backing Up to Cloud
If backing up to cloud storage:

1. **Encrypt the backup** first
2. **Review what's in the data** (it's YOUR personal data)
3. Consider **excluding sensitive source types**

### Before Selling/Disposing Device
1. **Delete the data directory**: `rm -rf data/`
2. **Wipe free space** with secure delete tools
3. Or perform a **full disk wipe**

## 📝 Configuration

Disable specific monitors in `backend/config.py`:

```python
# Disable screen monitoring
ENABLE_SCREEN_MONITOR = False

# Disable keystroke monitoring
ENABLE_KEYSTROKE_MONITOR = False

# Disable clipboard monitoring
ENABLE_CLIPBOARD_MONITOR = False
```

---

**Questions?** See [PRIVACY.md](docs/PRIVACY.md) for more details.

