# 🔌 ATLES-ECHO Integration Guide

**Version:** v0.1  
**Date:** November 29, 2025

---

## 🎯 Integration Philosophy

ECHO is designed to be the **central knowledge hub** for all your AI systems. Each system queries ECHO instead of maintaining its own embedding/knowledge infrastructure.

---

## 📚 Integration Methods

### 1. Python Client (Recommended)

```python
from core.echo_client import EchoClient

# Initialize client
echo = EchoClient(
    base_url="http://localhost:8000",
    api_key="your-api-key"
)

# Use in your system
context = echo.get_context("user query", max_results=5)
```

### 2. Direct HTTP API

```python
import requests

headers = {"X-API-Key": "your-api-key"}
response = requests.get(
    "http://localhost:8000/api/search",
    params={"q": "query", "limit": 10},
    headers=headers
)
results = response.json()["results"]
```

---

## 🔗 System Integrations

### ATLES Integration

**Use Case:** Get relevant context for user conversations

```python
# In atles/core/conversation.py

from core.echo_client import EchoClient

class AtlesConversation:
    def __init__(self):
        self.echo = EchoClient()
    
    async def generate_response(self, user_message: str):
        # Get relevant context from ECHO
        context = self.echo.get_context(user_message, max_results=3)
        
        # Build context string
        context_str = "\n\n".join([
            f"[{item['source']}]\n{item['content']}"
            for item in context
        ])
        
        # Add to system prompt
        system_prompt = f"""You are ATLES. Here is relevant context:

{context_str}

Use this context to provide informed responses."""
        
        # Generate response with LLM
        response = await self.llm.generate(
            user_message,
            system_prompt=system_prompt
        )
        
        # Store conversation in ECHO
        self.echo.store_knowledge(
            content=f"User: {user_message}\nATLES: {response}",
            source_type="conversation",
            metadata={"timestamp": datetime.now().isoformat()}
        )
        
        return response
```

---

### Phoenix Integration

**Use Case:** Find similar code patterns

```python
# In phoenix/code_generation.py

from core.echo_client import EchoClient

class PhoenixCodeGen:
    def __init__(self):
        self.echo = EchoClient()
    
    def generate_code(self, description: str, language: str):
        # Search for similar code patterns
        similar_code = self.echo.search(
            f"{description} {language}",
            limit=3,
            source_type="file"
        )
        
        # Extract code examples
        examples = [result['content'] for result in similar_code]
        
        # Use examples in prompt
        prompt = f"""Generate {language} code for: {description}

Similar examples from your codebase:

{chr(10).join(examples)}

Generate improved code following these patterns:"""
        
        # Generate with LLM
        code = self.llm.generate(prompt)
        
        # Store generated code in ECHO
        self.echo.store_knowledge(
            content=code,
            source_type="manual",
            metadata={"language": language, "generated": True}
        )
        
        return code
```

---

### SENTINEL Integration

**Use Case:** Interest profiling for paper filtering

```python
# In atles-sentinel/core/relevance_filter.py

from core.echo_client import EchoClient

class SentinelRelevanceFilter:
    def __init__(self):
        self.echo = EchoClient()
    
    async def is_paper_relevant(self, paper: Dict) -> bool:
        # Get user interests from ECHO
        user_interests = self.echo.search(
            "research interests",
            limit=20,
            source_type="conversation"
        )
        
        # Calculate similarity with paper abstract
        similarities = []
        for interest in user_interests:
            similarity = self.echo.similarity(
                paper['abstract'],
                interest['content']
            )
            similarities.append(similarity)
        
        # Paper is relevant if max similarity > threshold
        max_similarity = max(similarities) if similarities else 0
        
        # Store relevant papers in ECHO
        if max_similarity > 0.6:
            self.echo.store_knowledge(
                content=f"{paper['title']}\n\n{paper['abstract']}",
                source_type="web",
                source_path=paper.get('url', ''),
                metadata={
                    "paper_id": paper['id'],
                    "relevance_score": max_similarity
                }
            )
        
        return max_similarity > 0.6
```

---

### Phoenix-IRIS Integration

**Use Case:** Research context for paper analysis

```python
# In phoenix-iris/core/research.py

from core.echo_client import EchoClient

class IRISResearch:
    def __init__(self):
        self.echo = EchoClient()
    
    async def analyze_paper(self, paper_text: str):
        # Extract key concepts
        concepts = self.extract_concepts(paper_text)
        
        # Search ECHO for related knowledge
        related = []
        for concept in concepts:
            results = self.echo.search(concept, limit=2)
            related.extend(results)
        
        # Build research context
        context = f"""Related knowledge from your research:

{chr(10).join([r['content'] for r in related])}"""
        
        # Analyze paper with context
        analysis = await self.llm.analyze(
            paper_text,
            context=context
        )
        
        # Store analysis in ECHO
        self.echo.store_knowledge(
            content=f"Analysis: {analysis}",
            source_type="manual",
            metadata={"paper_concepts": concepts}
        )
        
        return analysis
```

---

## 🎨 Example: Complete Workflow

```python
"""
Example: User asks ATLES about a research topic
"""

# 1. ATLES receives user query
user_query = "How do transformer models work?"

# 2. ATLES queries ECHO for context
from core.echo_client import EchoClient
echo = EchoClient()

context = echo.get_context(user_query, max_results=5)

# Context might include:
# - Papers user read about transformers (SENTINEL stored)
# - Code user wrote using transformers (Phoenix stored)
# - Previous conversations about transformers (ATLES stored)
# - Research notes about attention mechanisms (Phoenix-IRIS stored)

# 3. ATLES uses context to generate informed response
context_str = "\n\n".join([f"{c['source']}: {c['content']}" for c in context])

response = atles_llm.generate(
    query=user_query,
    context=context_str
)

# 4. ATLES stores conversation in ECHO
echo.store_knowledge(
    content=f"Q: {user_query}\nA: {response}",
    source_type="conversation",
    metadata={"timestamp": datetime.now().isoformat()}
)

# Now this conversation becomes part of future context!
```

---

## ⚡ Performance Best Practices

### 1. Batch Embeddings When Possible

```python
# Bad: Multiple API calls
for text in texts:
    embedding = echo.embed(text)

# Good: Single batch call
embeddings = echo.embed_batch(texts)
```

### 2. Cache Results

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_cached_context(query: str):
    return echo.get_context(query)
```

### 3. Use Appropriate Thresholds

```python
# High precision (fewer but more relevant results)
results = echo.search(query, threshold=0.8)

# High recall (more results, some less relevant)
results = echo.search(query, threshold=0.3)
```

### 4. Filter by Source Type

```python
# Only search code files
code_results = echo.search(query, source_type="file")

# Only search papers
paper_results = echo.search(query, source_type="web")
```

---

## 🔒 Security Considerations

### API Key Management

```python
# Use environment variables
import os
api_key = os.getenv("ECHO_API_KEY")

echo = EchoClient(api_key=api_key)
```

### Rate Limiting

ECHO enforces rate limits per API key:
- `/api/embed`: 100 req/min
- `/api/search`: 200 req/min

Implement exponential backoff:

```python
import time
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(
    wait=wait_exponential(multiplier=1, min=4, max=10),
    stop=stop_after_attempt(3)
)
def safe_search(query: str):
    return echo.search(query)
```

---

## 🧪 Testing Integration

```python
import pytest
from core.echo_client import EchoClient

@pytest.fixture
def echo_client():
    return EchoClient(base_url="http://localhost:8000")

def test_embedding(echo_client):
    embedding = echo_client.embed("test text")
    assert len(embedding) == 768
    assert -1 <= embedding[0] <= 1  # Normalized

def test_search(echo_client):
    # Store test knowledge
    echo_client.store_knowledge("test content", source_type="manual")
    
    # Search for it
    results = echo_client.search("test content")
    assert len(results) > 0
    assert results[0]['similarity'] > 0.9

def test_context_retrieval(echo_client):
    context = echo_client.get_context("machine learning")
    assert isinstance(context, list)
```

---

## 📊 Monitoring Integration

```python
import time
from loguru import logger

class MonitoredEchoClient(EchoClient):
    """ECHO client with monitoring"""
    
    def search(self, *args, **kwargs):
        start = time.time()
        try:
            results = super().search(*args, **kwargs)
            duration = time.time() - start
            
            logger.info(
                f"ECHO search completed in {duration:.3f}s "
                f"(results: {len(results)})"
            )
            return results
        except Exception as e:
            logger.error(f"ECHO search failed: {e}")
            raise
```

---

## 🎯 Next Steps

1. **Install ECHO**: Follow installation guide
2. **Start service**: `uvicorn backend.main:app`
3. **Test integration**: Use example code above
4. **Monitor performance**: Watch logs and metrics
5. **Optimize**: Tune thresholds and caching

---

**Need Help?** Check the [API Specification](../api/API_SPEC.md) or [Architecture Overview](OVERVIEW.md)

