# 🏗️ ATLES-ECHO Architecture Overview

**Date:** November 29, 2025  
**Version:** v0.1

---

## 🎯 System Philosophy

ECHO is designed around three core principles:

1. **Single Source of Truth** - One unified knowledge base for all AI systems
2. **Privacy-First** - All data stays local, encrypted, and user-controlled
3. **Always Learning** - Continuous observation and pattern recognition

---

## 📐 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      ATLES-ECHO System                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                    Web UI (React)                          │ │
│  │  - Dashboard                                               │ │
│  │  - Knowledge explorer                                      │ │
│  │  - Settings & privacy controls                            │ │
│  └──────────────────────────┬─────────────────────────────────┘ │
│                             │ HTTP/WebSocket                    │
│  ┌──────────────────────────▼─────────────────────────────────┐ │
│  │                 FastAPI Backend                            │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐                 │ │
│  │  │ Embed    │  │ Search   │  │ Profile  │                 │ │
│  │  │ Route    │  │ Route    │  │ Route    │                 │ │
│  │  └─────┬────┘  └────┬─────┘  └────┬─────┘                 │ │
│  └────────┼────────────┼─────────────┼───────────────────────┘ │
│           │            │             │                          │
│  ┌────────▼────────────▼─────────────▼───────────────────────┐ │
│  │              Service Layer                                 │ │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐          │ │
│  │  │ Embedding  │  │ Search     │  │ Knowledge  │          │ │
│  │  │ Service    │  │ Service    │  │ Service    │          │ │
│  │  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘          │ │
│  └────────┼───────────────┼───────────────┼─────────────────┘ │
│           │               │               │                    │
│  ┌────────▼───────────────▼───────────────▼─────────────────┐ │
│  │                   Core Layer                              │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │ │
│  │  │ Embedding    │  │ Vector DB    │  │ Knowledge    │   │ │
│  │  │ Engine       │  │ (FAISS)      │  │ Base         │   │ │
│  │  │ (Champion)   │  │              │  │ (SQLite)     │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                  │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                   Watcher Layer                           │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │ │
│  │  │ File         │  │ Idle         │  │ Web          │   │ │
│  │  │ Watcher      │  │ Detector     │  │ Scraper      │   │ │
│  │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘   │ │
│  └─────────┼──────────────────┼──────────────────┼───────────┘ │
│            │                  │                  │              │
│  ┌─────────▼──────────────────▼──────────────────▼───────────┐ │
│  │                    Event Bus                              │ │
│  │  - File changes                                           │ │
│  │  - Idle events                                            │ │
│  │  - New content                                            │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                               │
                               │ REST API
                               │
         ┌─────────────────────┼─────────────────────┐
         │                     │                     │
    ┌────▼────┐           ┌────▼────┐          ┌────▼────┐
    │ ATLES   │           │ Phoenix │          │SENTINEL │
    └─────────┘           └─────────┘          └─────────┘
```

---

## 🧩 Component Details

### 1. Web UI Layer (React + TypeScript)

**Purpose:** User interaction and visualization

**Components:**
- **Dashboard**: Real-time stats, recent activity, system health
- **Knowledge Explorer**: Browse and search embedded knowledge
- **Settings**: Privacy controls, data management, integrations
- **Visualizations**: Embedding space visualization, interest graphs

**Tech Stack:**
- React 18 + TypeScript
- Tailwind CSS for styling
- Recharts for data visualization
- React Query for API state management
- WebSockets for real-time updates

---

### 2. API Layer (FastAPI)

**Purpose:** RESTful API for all interactions

**Routes:**

#### Embedding Routes (`/api/embed`)
- `POST /api/embed` - Single text embedding
- `POST /api/embed/batch` - Batch embedding
- `POST /api/embed/file` - Embed file content

#### Search Routes (`/api/search`)
- `GET /api/search` - Semantic search
- `POST /api/search/advanced` - Multi-filter search
- `POST /api/similarity` - Pairwise similarity

#### Knowledge Routes (`/api/knowledge`)
- `GET /api/knowledge/context` - Get relevant context
- `POST /api/knowledge/store` - Store new knowledge
- `DELETE /api/knowledge/{id}` - Delete knowledge

#### Profile Routes (`/api/profile`)
- `GET /api/profile/interests` - User interests
- `GET /api/profile/patterns` - Usage patterns
- `PUT /api/profile/update` - Update profile

#### System Routes (`/api/system`)
- `GET /api/system/health` - Health check
- `GET /api/system/stats` - System statistics
- `POST /api/system/pause` - Pause watching

---

### 3. Service Layer (Business Logic)

**Purpose:** Core business logic and orchestration

#### Embedding Service
```python
class EmbeddingService:
    def embed_text(text: str) -> np.ndarray
    def embed_batch(texts: List[str]) -> np.ndarray
    def embed_file(file_path: str) -> Dict
```

#### Search Service
```python
class SearchService:
    def search(query: str, filters: Dict) -> List[Result]
    def similarity(text1: str, text2: str) -> float
    def get_context(query: str, max_results: int) -> List[Result]
```

#### Knowledge Service
```python
class KnowledgeService:
    def store(content: str, metadata: Dict) -> str
    def retrieve(id: str) -> Dict
    def delete(id: str) -> bool
    def update_graph(knowledge: Dict) -> None
```

---

### 4. Core Layer (Data Processing)

#### Embedding Engine
**Model:** ATLES Champion (`spartan8806/atles-champion-embedding`)
- **Architecture:** MPNet-base (768-dim)
- **Performance:** Top-10 worldwide on MTEB
- **Speed:** ~200 embeddings/sec (GPU)

```python
from sentence_transformers import SentenceTransformer

class EmbeddingEngine:
    def __init__(self):
        self.model = SentenceTransformer('spartan8806/atles-champion-embedding')
    
    def encode(self, texts: List[str]) -> np.ndarray:
        return self.model.encode(texts, normalize_embeddings=True)
```

#### Vector Database (FAISS)
**Purpose:** Fast similarity search

```python
import faiss

class VectorDB:
    def __init__(self, dimension: int = 768):
        self.index = faiss.IndexFlatIP(dimension)  # Inner product (cosine)
    
    def add(self, embeddings: np.ndarray) -> List[int]:
        return self.index.add(embeddings)
    
    def search(self, query: np.ndarray, k: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        return self.index.search(query, k)
```

#### Knowledge Base (SQLite)
**Purpose:** Metadata and relationships

**Schema:**
```sql
CREATE TABLE knowledge (
    id TEXT PRIMARY KEY,
    content TEXT,
    embedding_id INTEGER,
    source_type TEXT,  -- file, web, conversation
    source_path TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    metadata JSON
);

CREATE TABLE interests (
    id TEXT PRIMARY KEY,
    topic TEXT,
    weight REAL,
    last_updated TIMESTAMP
);

CREATE TABLE relationships (
    id TEXT PRIMARY KEY,
    knowledge_id_1 TEXT,
    knowledge_id_2 TEXT,
    relationship_type TEXT,
    strength REAL
);
```

---

### 5. Watcher Layer (Event Monitoring)

#### File Watcher
```python
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class FileWatcher:
    def __init__(self, paths: List[str]):
        self.observer = Observer()
        self.handler = EchoFileHandler()
    
    def on_modified(self, event):
        # Extract content
        # Generate embedding
        # Store in knowledge base
```

#### Idle Detector (Windows)
```python
import ctypes

class IdleDetector:
    def get_idle_time(self) -> float:
        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_uint)]
        
        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
        
        millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
        return millis / 1000.0
```

#### Web Scraper
```python
import aiohttp
from bs4 import BeautifulSoup

class WebScraper:
    def __init__(self, whitelist: List[str]):
        self.whitelist = whitelist
        self.rate_limiter = RateLimiter(requests_per_second=0.5)
    
    async def scrape(self, url: str) -> Dict:
        # Check whitelist
        # Respect robots.txt
        # Rate limit
        # Extract content
        # Return structured data
```

---

## 📊 Data Flow

### Embedding Flow
```
1. Watcher detects new content
   ↓
2. Event Bus receives event
   ↓
3. Embedding Service generates embedding
   ↓
4. Vector DB stores embedding
   ↓
5. Knowledge Base stores metadata
   ↓
6. Web UI updates (WebSocket)
```

### Search Flow
```
1. User/System sends search query
   ↓
2. API Route receives request
   ↓
3. Search Service generates query embedding
   ↓
4. Vector DB finds similar embeddings
   ↓
5. Knowledge Base retrieves metadata
   ↓
6. Results returned to caller
```

---

## 🔄 Event Bus

**Purpose:** Decouple watchers from processors

**Implementation:** Redis Pub/Sub or in-memory queue

**Events:**
- `file.created` - New file created
- `file.modified` - File modified
- `file.deleted` - File deleted
- `idle.detected` - User idle
- `web.scraped` - New web content
- `knowledge.stored` - New knowledge added

---

## 🗄️ Storage Architecture

```
data/
├── embeddings/
│   ├── main.faiss           # FAISS index
│   ├── metadata.json        # Index metadata
│   └── backups/             # Periodic backups
├── metadata/
│   ├── knowledge.db         # SQLite database
│   └── backups/             # Daily backups
├── cache/
│   ├── file_hashes.json     # File change detection
│   └── temp/                # Temporary files
└── logs/
    ├── app.log              # Application logs
    └── events.log           # Event logs
```

---

## 🔒 Security Architecture

### Encryption at Rest
- AES-256 for knowledge database
- Encrypted FAISS index (optional)
- Hashed file paths

### Access Control
- API key authentication
- Per-system rate limiting
- Audit logging

### Privacy Controls
- User-configurable whitelist/blacklist
- Easy data deletion
- Pause/resume functionality
- Selective monitoring

---

## 🚀 Performance Optimizations

### Embedding Generation
- Batch processing (up to 32 texts)
- GPU acceleration (optional)
- Embedding cache for unchanged content

### Vector Search
- FAISS optimizations (IVF, PQ for large datasets)
- Approximate nearest neighbors (ANN)
- Index sharding for >10M embeddings

### API Response
- Redis caching for frequent queries
- Database connection pooling
- Async I/O throughout

---

## 🔌 Integration Points

### ATLES Integration
```python
# ATLES queries ECHO for relevant context
echo_client = EchoClient("http://localhost:8000")
context = echo_client.get_context(user_query, max_results=5)
```

### Phoenix Integration
```python
# Phoenix queries for code patterns
code_context = echo_client.search_code(code_snippet, limit=3)
```

### SENTINEL Integration
```python
# SENTINEL uses interest profile
interests = echo_client.get_user_interests()
```

---

## 📈 Scalability

### Horizontal Scaling
- Multiple FastAPI workers (Gunicorn/Uvicorn)
- Distributed FAISS (multi-GPU)
- Database replication (read replicas)

### Vertical Scaling
- GPU for faster embedding
- SSD for faster I/O
- More RAM for larger indexes

### Expected Capacity
- **1M embeddings**: 3GB storage, <100ms search
- **10M embeddings**: 30GB storage, <200ms search
- **100M embeddings**: 300GB storage, <500ms search (with IVF)

---

## 🧪 Testing Strategy

### Unit Tests
- Core embedding functionality
- Vector DB operations
- Knowledge Base queries

### Integration Tests
- End-to-end API tests
- Watcher integration tests
- Multi-system integration tests

### Performance Tests
- Embedding speed benchmarks
- Search latency tests
- Concurrent request handling

---

## 📊 Monitoring & Observability

### Metrics
- Embedding throughput
- Search latency (p50, p95, p99)
- API request rates
- Storage usage

### Logging
- Structured logging (JSON)
- Log levels (DEBUG, INFO, WARN, ERROR)
- Centralized logging (optional)

### Alerts
- High error rate
- Slow response times
- Storage threshold exceeded
- Service health checks

---

**Next:** [API Specification](../api/API_SPEC.md)

