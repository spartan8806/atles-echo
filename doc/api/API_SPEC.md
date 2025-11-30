# 📡 ATLES-ECHO API Specification

**Version:** v0.1  
**Base URL:** `http://localhost:8000`  
**Content-Type:** `application/json`

---

## 🔐 Authentication

All API endpoints require an API key in the header:

```http
X-API-Key: your-api-key-here
```

---

## 📚 Endpoints

### 🧠 Embedding Endpoints

#### POST `/api/embed`
Generate embedding for a single text.

**Request:**
```json
{
  "text": "This is the text to embed",
  "normalize": true
}
```

**Response:**
```json
{
  "embedding": [0.123, -0.456, ...],  // 768-dim array
  "dimension": 768,
  "model": "spartan8806/atles-champion-embedding"
}
```

#### POST `/api/embed/batch`
Generate embeddings for multiple texts.

**Request:**
```json
{
  "texts": ["Text 1", "Text 2", "Text 3"],
  "normalize": true
}
```

**Response:**
```json
{
  "embeddings": [[...], [...], [...]],
  "dimension": 768,
  "count": 3
}
```

#### POST `/api/embed/file`
Embed content from a file.

**Request:**
```json
{
  "file_path": "d:\\.atles\\README.md",
  "chunk_size": 512,
  "overlap": 50
}
```

**Response:**
```json
{
  "knowledge_ids": ["abc123", "def456"],
  "chunk_count": 2,
  "file_path": "d:\\.atles\\README.md"
}
```

---

### 🔍 Search Endpoints

#### GET `/api/search`
Semantic search across knowledge base.

**Query Parameters:**
- `q` (string, required): Search query
- `limit` (int, default: 10): Max results
- `threshold` (float, default: 0.5): Similarity threshold
- `source_type` (string, optional): Filter by source type

**Example:**
```http
GET /api/search?q=embedding models&limit=5&threshold=0.7
```

**Response:**
```json
{
  "results": [
    {
      "id": "abc123",
      "content": "ATLES Champion is a top-10 embedding model...",
      "similarity": 0.89,
      "source_type": "file",
      "source_path": "README.md",
      "created_at": "2025-11-29T10:00:00Z"
    }
  ],
  "count": 5,
  "query": "embedding models"
}
```

#### POST `/api/search/advanced`
Advanced search with multiple filters.

**Request:**
```json
{
  "query": "machine learning",
  "filters": {
    "source_type": "web",
    "date_from": "2025-11-01",
    "date_to": "2025-11-30"
  },
  "limit": 10,
  "threshold": 0.6
}
```

**Response:**
```json
{
  "results": [...],
  "count": 10,
  "filters_applied": {...}
}
```

#### POST `/api/similarity`
Calculate similarity between two texts.

**Request:**
```json
{
  "text1": "First text",
  "text2": "Second text"
}
```

**Response:**
```json
{
  "similarity": 0.85,
  "method": "cosine"
}
```

---

### 📖 Knowledge Endpoints

#### POST `/api/knowledge/store`
Store new knowledge in the database.

**Request:**
```json
{
  "content": "This is important knowledge to remember",
  "source_type": "manual",
  "metadata": {
    "tags": ["important", "ai"],
    "category": "research"
  }
}
```

**Response:**
```json
{
  "id": "abc123",
  "embedding_id": 42,
  "created_at": "2025-11-29T10:00:00Z"
}
```

#### GET `/api/knowledge/context`
Get relevant context for a query.

**Query Parameters:**
- `query` (string, required): Context query
- `max_results` (int, default: 5): Max context items

**Response:**
```json
{
  "context": [
    {
      "content": "Relevant context 1...",
      "similarity": 0.92,
      "source": "file://README.md"
    }
  ],
  "count": 5
}
```

#### GET `/api/knowledge/{id}`
Retrieve specific knowledge by ID.

**Response:**
```json
{
  "id": "abc123",
  "content": "Knowledge content...",
  "source_type": "file",
  "source_path": "README.md",
  "created_at": "2025-11-29T10:00:00Z",
  "metadata": {...}
}
```

#### DELETE `/api/knowledge/{id}`
Delete knowledge by ID.

**Response:**
```json
{
  "success": true,
  "id": "abc123"
}
```

---

### 👤 Profile Endpoints

#### GET `/api/profile/interests`
Get user interest profile.

**Response:**
```json
{
  "interests": [
    {
      "topic": "machine learning",
      "weight": 0.95,
      "last_updated": "2025-11-29T10:00:00Z"
    },
    {
      "topic": "embeddings",
      "weight": 0.88,
      "last_updated": "2025-11-28T15:30:00Z"
    }
  ],
  "embedding": [0.123, -0.456, ...],
  "last_updated": "2025-11-29T10:00:00Z"
}
```

#### GET `/api/profile/patterns`
Get usage patterns and statistics.

**Response:**
```json
{
  "patterns": {
    "most_active_hours": [9, 10, 14, 15, 20],
    "top_file_types": [".py", ".md", ".ts"],
    "top_topics": ["AI", "embeddings", "consciousness"],
    "avg_session_length": 120
  },
  "statistics": {
    "total_embeddings": 15234,
    "total_searches": 892,
    "knowledge_items": 3421
  }
}
```

#### PUT `/api/profile/update`
Update user profile preferences.

**Request:**
```json
{
  "interests": ["AI", "consciousness research"],
  "watch_paths": ["d:\\.atles", "d:\\projects"],
  "whitelist_domains": ["arxiv.org", "pubmed.gov"]
}
```

**Response:**
```json
{
  "success": true,
  "updated_at": "2025-11-29T10:00:00Z"
}
```

---

### ⚙️ System Endpoints

#### GET `/api/system/health`
Health check.

**Response:**
```json
{
  "status": "healthy",
  "uptime": 86400,
  "version": "0.1.0",
  "components": {
    "embedding_engine": "healthy",
    "vector_db": "healthy",
    "knowledge_db": "healthy",
    "watchers": "healthy"
  }
}
```

#### GET `/api/system/stats`
System statistics.

**Response:**
```json
{
  "statistics": {
    "total_embeddings": 15234,
    "total_knowledge_items": 3421,
    "database_size_mb": 524,
    "index_size_mb": 158,
    "avg_embedding_time_ms": 45,
    "avg_search_time_ms": 12
  },
  "performance": {
    "embeddings_per_second": 220,
    "searches_per_second": 150
  }
}
```

#### POST `/api/system/pause`
Pause all watchers.

**Request:**
```json
{
  "duration_minutes": 60
}
```

**Response:**
```json
{
  "success": true,
  "paused_until": "2025-11-29T11:00:00Z"
}
```

#### POST `/api/system/resume`
Resume all watchers.

**Response:**
```json
{
  "success": true,
  "resumed_at": "2025-11-29T10:30:00Z"
}
```

---

### 🌐 WebSocket Endpoints

#### WS `/ws/events`
Real-time event stream.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/events');
```

**Events:**
```json
{
  "type": "file.modified",
  "data": {
    "path": "d:\\.atles\\README.md",
    "embedding_id": 123,
    "timestamp": "2025-11-29T10:00:00Z"
  }
}

{
  "type": "knowledge.stored",
  "data": {
    "id": "abc123",
    "content_preview": "New knowledge...",
    "timestamp": "2025-11-29T10:00:00Z"
  }
}

{
  "type": "idle.detected",
  "data": {
    "idle_minutes": 15,
    "timestamp": "2025-11-29T10:00:00Z"
  }
}
```

---

## 🚨 Error Responses

All errors follow this format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {...}
  }
}
```

### Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `INVALID_API_KEY` | 401 | Invalid or missing API key |
| `INVALID_INPUT` | 400 | Invalid request parameters |
| `NOT_FOUND` | 404 | Resource not found |
| `EMBEDDING_FAILED` | 500 | Embedding generation failed |
| `SEARCH_FAILED` | 500 | Search operation failed |
| `STORAGE_FAILED` | 500 | Storage operation failed |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |

---

## 📊 Rate Limits

| Endpoint | Limit | Window |
|----------|-------|--------|
| `/api/embed` | 100 req/min | Per API key |
| `/api/embed/batch` | 20 req/min | Per API key |
| `/api/search` | 200 req/min | Per API key |
| `/api/knowledge/*` | 100 req/min | Per API key |

---

## 🔧 Client Libraries

### Python Client

```python
from echo_client import EchoClient

client = EchoClient(
    base_url="http://localhost:8000",
    api_key="your-api-key"
)

# Embed text
embedding = client.embed("Hello world")

# Search
results = client.search("machine learning", limit=5)

# Get context
context = client.get_context("What is ATLES?", max_results=3)
```

### TypeScript Client

```typescript
import { EchoClient } from '@atles/echo-client';

const client = new EchoClient({
  baseUrl: 'http://localhost:8000',
  apiKey: 'your-api-key'
});

// Embed text
const embedding = await client.embed('Hello world');

// Search
const results = await client.search('machine learning', { limit: 5 });

// Get context
const context = await client.getContext('What is ATLES?', { maxResults: 3 });
```

---

## 🧪 Example Usage

### Complete Workflow

```python
# 1. Initialize client
client = EchoClient("http://localhost:8000", api_key="...")

# 2. Store knowledge
knowledge_id = client.store_knowledge(
    content="ATLES Champion is a top-10 embedding model",
    source_type="manual",
    metadata={"category": "ai-models"}
)

# 3. Search for it
results = client.search("top embedding models", limit=1)
print(results[0]['content'])  # "ATLES Champion is a top-10..."

# 4. Get user interests
interests = client.get_interests()
print(interests['interests'])  # [{"topic": "embeddings", ...}]

# 5. Get relevant context
context = client.get_context("Tell me about ATLES", max_results=5)
```

---

**Next:** [Development Guide](../architecture/DEVELOPMENT.md)

