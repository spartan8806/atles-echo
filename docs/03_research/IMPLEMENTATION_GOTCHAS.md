# Implementation Gotchas & Solutions

## 🚨 Critical Issues You WILL Hit in Phase 1

This document addresses the two major technical walls you'll encounter when building The Watcher.

---

## ❌ Gotcha #1: The 512 Token Limit

### The Problem

**CodeBERT (and all BERT models) has a hard limit of 512 tokens.**

```python
# This will FAIL or TRUNCATE:
file_content = read_file("users.ex")  # 2000 tokens
embedding = codebert.encode(file_content)  # ❌ Only gets first 512!
```

**Real-world example**:
```elixir
# users.ex (1500 tokens)
defmodule MyApp.Users do
  def get_users() do
    # ... 200 lines of code
  end
  
  def create_user() do
    # ... 100 lines
  end
  # ... more functions
end
```

If you embed the whole file:
- ❌ Truncates at line ~200
- ❌ Loses `create_user()` entirely
- ❌ Can't find similar code in bottom half of file

### ✅ The Fix: Sliding Window Chunking + AST Parsing

**Strategy 1: Function-Level Chunking (RECOMMENDED)**

Parse the AST, extract each function, embed separately.

```python
class CodeWatcher:
    def __init__(self, model_name="microsoft/codebert-base"):
        self.model = SentenceTransformer(model_name)
        self.max_tokens = 512
    
    def index_file(self, file_path):
        """Index file by functions, not whole file"""
        
        # Parse AST to extract functions
        functions = self.extract_functions(file_path)
        
        embeddings = []
        metadata = []
        
        for func in functions:
            # Check token count
            tokens = self.tokenize(func.code)
            if len(tokens) > self.max_tokens:
                # Function too big - chunk it further
                chunks = self.chunk_large_function(func.code)
                for chunk in chunks:
                    emb = self.model.encode(chunk)
                    embeddings.append(emb)
                    metadata.append({
                        "file": file_path,
                        "function": func.name,
                        "chunk": chunk.id,
                        "lines": f"{chunk.start_line}-{chunk.end_line}"
                    })
            else:
                # Function fits in one embedding
                emb = self.model.encode(func.code)
                embeddings.append(emb)
                metadata.append({
                    "file": file_path,
                    "function": func.name,
                    "lines": f"{func.start_line}-{func.end_line}"
                })
        
        return embeddings, metadata
    
    def extract_functions(self, file_path):
        """Extract functions using AST parsing"""
        
        # Language-specific parsers
        if file_path.endswith('.py'):
            return self.extract_python_functions(file_path)
        elif file_path.endswith('.ex'):
            return self.extract_elixir_functions(file_path)
        elif file_path.endswith('.js'):
            return self.extract_javascript_functions(file_path)
        else:
            # Fallback: naive chunking
            return self.naive_chunk_file(file_path)
```

**Python Example (using `ast` module)**:

```python
import ast

def extract_python_functions(file_path):
    """Parse Python file, extract functions"""
    
    with open(file_path) as f:
        code = f.read()
    
    tree = ast.parse(code)
    functions = []
    
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            # Get function source
            func_code = ast.get_source_segment(code, node)
            
            functions.append({
                "name": node.name,
                "code": func_code,
                "start_line": node.lineno,
                "end_line": node.end_lineno
            })
    
    return functions

# Result:
# [
#   {"name": "get_users", "code": "def get_users():\n    ...", "start_line": 5, "end_line": 20},
#   {"name": "create_user", "code": "def create_user():\n    ...", "start_line": 22, "end_line": 35}
# ]
```

**Elixir Example (using regex - simpler than full AST)**:

```python
import re

def extract_elixir_functions(file_path):
    """Extract Elixir functions using regex"""
    
    with open(file_path) as f:
        code = f.read()
    
    # Match function definitions
    pattern = r'def\s+(\w+).*?do\n(.*?)\n\s*end'
    
    functions = []
    for match in re.finditer(pattern, code, re.DOTALL):
        func_name = match.group(1)
        func_code = match.group(0)
        
        # Find line numbers
        start_line = code[:match.start()].count('\n') + 1
        end_line = code[:match.end()].count('\n') + 1
        
        functions.append({
            "name": func_name,
            "code": func_code,
            "start_line": start_line,
            "end_line": end_line
        })
    
    return functions
```

**Strategy 2: Overlapping Sliding Window (Fallback)**

For languages without AST support:

```python
def sliding_window_chunk(code, window_size=400, overlap=100):
    """Chunk code with overlap to preserve context"""
    
    lines = code.split('\n')
    chunks = []
    
    i = 0
    while i < len(lines):
        # Take window_size lines
        chunk_lines = lines[i:i+window_size]
        
        chunks.append({
            "code": '\n'.join(chunk_lines),
            "start_line": i + 1,
            "end_line": i + len(chunk_lines)
        })
        
        # Move forward by (window_size - overlap)
        i += (window_size - overlap)
    
    return chunks

# Result:
# Chunk 1: Lines 1-400
# Chunk 2: Lines 301-700 (overlaps lines 301-400 from Chunk 1)
# Chunk 3: Lines 601-1000
```

**Why Overlap?**
- Preserves context across boundaries
- A function split across chunks appears in both
- Better for similarity matching

### 📊 Comparison: Chunking Strategies

| Strategy | Pros | Cons | Use When |
|----------|------|------|----------|
| **Function-level (AST)** | ✅ Semantic boundaries<br>✅ Accurate metadata<br>✅ Best similarity | ❌ Needs parser per language<br>❌ Complex | Python, JS, known languages |
| **Sliding window** | ✅ Language-agnostic<br>✅ Simple<br>✅ Always works | ❌ Arbitrary boundaries<br>❌ Less accurate | Unknown languages, config files |
| **Whole file** | ✅ Simplest | ❌ Truncates!<br>❌ Loses context | ❌ DON'T USE |

### 🎯 Recommended Approach for MVP

**Phase 1**: Function-level for Python only
```python
# Just support Python to prove concept
if file.endswith('.py'):
    functions = extract_python_functions(file)
    index_functions(functions)
else:
    skip()  # Handle later
```

**Phase 2**: Add more languages
- JavaScript: Use `esprima` or `acorn`
- Elixir: Use regex patterns (good enough)
- Go: Use `go/ast` package

**Phase 3**: Fallback strategy
- Sliding window for unsupported languages

---

## ❌ Gotcha #2: The StackOverflow Dump Problem

### The Problem

**The StackOverflow dump is MASSIVE (~200GB compressed, ~1TB uncompressed).**

```
stackoverflow.com-Posts.7z: 98GB compressed
When extracted: 500GB of XML
```

**If you try to index this**:
- ❌ Fills your hard drive
- ❌ Takes weeks to process
- ❌ FAISS index becomes 50GB+
- ❌ RAM explodes during indexing

### ✅ The Fix: Curated, Language-Specific Subsets

**Strategy 1: Official Documentation ONLY (MVP)**

```python
# Don't use StackOverflow yet - just docs!
KNOWLEDGE_SOURCES = {
    "python": [
        "https://docs.python.org/3/",
        "https://docs.djangoproject.com/",
        # Download HTML, extract text, index
    ],
    "elixir": [
        "https://hexdocs.pm/elixir/",
        "https://hexdocs.pm/phoenix/",
    ],
    "javascript": [
        "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
        "https://reactjs.org/docs/",
    ]
}

# Much smaller: ~100MB per language
```

**How to Scrape & Index Docs**:

```python
import requests
from bs4 import BeautifulSoup

class DocumentationIndexer:
    def scrape_docs(self, url, max_pages=1000):
        """Scrape documentation site"""
        
        visited = set()
        to_visit = [url]
        docs = []
        
        while to_visit and len(visited) < max_pages:
            current = to_visit.pop(0)
            if current in visited:
                continue
            
            visited.add(current)
            
            # Fetch page
            html = requests.get(current).text
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract main content
            content = soup.find('article') or soup.find('main')
            if content:
                text = content.get_text(separator='\n', strip=True)
                
                # Chunk into paragraphs
                for paragraph in text.split('\n\n'):
                    if len(paragraph) > 100:  # Skip tiny snippets
                        docs.append({
                            "source": current,
                            "text": paragraph,
                            "type": "documentation"
                        })
            
            # Find more pages
            for link in soup.find_all('a', href=True):
                href = link['href']
                if href.startswith(url):  # Same domain
                    to_visit.append(href)
        
        return docs
    
    def index_docs(self, docs):
        """Index documentation chunks"""
        
        texts = [doc["text"] for doc in docs]
        embeddings = self.librarian.encode(texts)
        
        # Add to FAISS
        self.faiss_index.add(embeddings)
        self.metadata.extend(docs)
```

**Storage**:
```
Python docs: ~50MB text → ~150MB FAISS index
Elixir docs: ~30MB text → ~90MB FAISS index
Total: Manageable!
```

**Strategy 2: Top StackOverflow Questions (Phase 2)**

Use the **StackExchange API** to get curated content:

```python
import requests

def get_top_questions(tag, max_questions=1000):
    """Get top SO questions via API"""
    
    url = "https://api.stackexchange.com/2.3/questions"
    params = {
        "order": "desc",
        "sort": "votes",  # Highest voted
        "tagged": tag,    # e.g., "python"
        "site": "stackoverflow",
        "pagesize": 100,
        "filter": "withbody"  # Include question body
    }
    
    questions = []
    page = 1
    
    while len(questions) < max_questions:
        params["page"] = page
        response = requests.get(url, params=params).json()
        
        for item in response.get("items", []):
            # Extract question + top answer
            question = {
                "title": item["title"],
                "body": item["body"],
                "tags": item["tags"],
                "score": item["score"],
                "url": item["link"]
            }
            
            # Get top answer
            answer = get_top_answer(item["question_id"])
            if answer:
                question["solution"] = answer
            
            questions.append(question)
        
        page += 1
        time.sleep(0.1)  # Rate limiting
    
    return questions

# Result: ~1000 best Python questions (~5MB)
```

**Curated Tags to Index**:

```python
STACKOVERFLOW_TAGS = {
    "python": ["python", "django", "flask", "pandas"],
    "elixir": ["elixir", "phoenix-framework", "ecto"],
    "javascript": ["javascript", "reactjs", "nodejs", "typescript"]
}

# Top 1000 per tag = ~5000 total questions
# Storage: ~50MB text → ~150MB FAISS
# Still manageable!
```

**Strategy 3: User's Browsing History (Phase 3)**

```python
# Index StackOverflow pages USER actually visits
if url.startswith("stackoverflow.com/questions/"):
    content = extract_answer(url)
    index_to_knowledge_base(content)

# Grows organically with user's research
# Only indexes what's relevant to THEIR work
```

### 📊 Knowledge Base Size Estimates

| Source | Raw Size | FAISS Index | Recommended |
|--------|----------|-------------|-------------|
| **Full SO Dump** | 1TB | 50GB | ❌ NO |
| **Language Docs** | 100MB | 300MB | ✅ MVP |
| **Top 1K SO per tag** | 50MB | 150MB | ✅ Phase 2 |
| **User's visited pages** | Grows | Grows | ✅ Phase 3 |

**Total for MVP**: ~500MB (very reasonable!)

---

## 🎯 Updated Phase 1 Implementation Plan

### Week 1: Code Watcher (Revised)

**Goal**: Index YOUR codebase with proper chunking

```python
# Step 1: Function extraction (Python only for MVP)
def index_codebase(root_dir):
    """Index all Python files"""
    
    for file in find_python_files(root_dir):
        # Extract functions (handles 512 token limit!)
        functions = extract_python_functions(file)
        
        for func in functions:
            # Embed function
            embedding = codebert.encode(func.code)
            
            # Store with metadata
            faiss_index.add(embedding)
            metadata.append({
                "file": file,
                "function": func.name,
                "lines": f"{func.start_line}-{func.end_line}",
                "code": func.code
            })
```

**Deliverables**:
- [x] AST-based function extraction
- [x] Token counting & validation
- [x] FAISS indexing per-function
- [x] Similarity search works

**Success Metric**: Find similar functions in YOUR code with 80%+ accuracy

### Week 2: Librarian (Revised)

**Goal**: Index official documentation (not StackOverflow yet!)

```python
# Step 1: Scrape Python docs
python_docs = scrape_docs("https://docs.python.org/3/")

# Step 2: Chunk into paragraphs
chunks = chunk_documentation(python_docs)

# Step 3: Index with mpnet
embeddings = mpnet.encode([c.text for c in chunks])
librarian_index.add(embeddings)
```

**Deliverables**:
- [x] Doc scraper (BeautifulSoup)
- [x] Text chunking
- [x] FAISS indexing
- [x] Search works

**Success Metric**: "How do I..." questions return relevant docs 85%+ of time

---

## 🛠️ Tools & Libraries Needed

### For AST Parsing

```bash
# Python
pip install ast  # Built-in!

# JavaScript
npm install esprima acorn

# For other languages: tree-sitter
pip install tree-sitter
pip install tree-sitter-python tree-sitter-javascript
```

### For Documentation Scraping

```bash
pip install beautifulsoup4
pip install requests
pip install lxml  # Faster HTML parsing
```

### For Token Counting

```bash
pip install transformers  # Has tokenizer
```

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("microsoft/codebert-base")

def count_tokens(text):
    return len(tokenizer.encode(text))

# Usage:
tokens = count_tokens("def foo(): pass")
if tokens > 512:
    print("Need to chunk!")
```

---

## 📋 Chunking Best Practices

### DO:
✅ Parse AST when possible (semantic boundaries)  
✅ Chunk by function/class (natural units)  
✅ Count tokens BEFORE embedding  
✅ Store metadata (file, line numbers)  
✅ Use overlap for sliding windows  

### DON'T:
❌ Embed entire files (will truncate!)  
❌ Use arbitrary character limits (breaks mid-word)  
❌ Forget to store source location  
❌ Try to index entire StackOverflow  
❌ Mix different chunk sizes in same index  

---

## 🎓 Key Takeaways

### Lesson 1: Token Limits Are Hard Limits
- All BERT models: 512 tokens max
- Longer input = silent truncation or crash
- **Always chunk before embedding!**

### Lesson 2: Data Curation > Data Volume
- 1000 good examples > 1M random examples
- Official docs > entire StackOverflow
- User's code > all of GitHub

### Lesson 3: Metadata is Critical
- Store source location for every embedding
- Need to show "Found in file X, line Y"
- Enable clickable links back to code

### Lesson 4: Start Small, Grow Smart
- **Week 1**: Python only, docs only
- **Week 2**: Add more languages
- **Week 3**: Add curated SO questions
- **Week 4**: Add user browsing history

---

**Updated Timeline**: Still 5 weeks, but now with proper chunking & realistic data sources! 🚀

