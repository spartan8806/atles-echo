"""Configuration management for ATLES-ECHO"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "ATLES-ECHO"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 5001  # Changed for Cloudflare tunnel
    API_KEY: str = "dev-api-key-change-in-production"
    
    # Auth (set via environment variables for security)
    ADMIN_PASSWORD: str = "Password1"  # CHANGE THIS!
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Embedding Model
    EMBEDDING_MODEL: str = "spartan8806/atles-champion-embedding"
    EMBEDDING_DIMENSION: int = 768
    EMBEDDING_BATCH_SIZE: int = 32
    EMBEDDING_DEVICE: str = "cpu"  # or "cuda"
    
    # Vector Database
    FAISS_INDEX_TYPE: str = "FlatIP"  # Inner Product (cosine similarity)
    FAISS_INDEX_PATH: str = "../data/embeddings/main.faiss"
    FAISS_METADATA_PATH: str = "../data/embeddings/metadata.json"
    
    # Knowledge Database
    DB_PATH: str = "../data/metadata/knowledge.db"
    
    # File Watcher
    WATCH_PATHS: List[str] = ["d:\\.atles"]
    WATCH_EXTENSIONS: List[str] = [".py", ".md", ".txt", ".json", ".ts", ".tsx"]
    IGNORE_PATTERNS: List[str] = [
        "*.pyc", "__pycache__", "node_modules", ".git", 
        "mteb_results_repo", "mteb", "*.db", "*.faiss", 
        ".venv", "venv", "env", "dist", "build", "site-packages",
        ".pytest_cache", ".mypy_cache", "__pypackages__"
    ]
    
    # Idle Detection
    IDLE_THRESHOLD_SECONDS: int = 300  # 5 minutes
    IDLE_CHECK_INTERVAL: int = 60  # Check every minute
    
    # Web Scraping
    SCRAPE_WHITELIST: List[str] = ["arxiv.org", "pubmed.ncbi.nlm.nih.gov"]
    SCRAPE_RATE_LIMIT: float = 0.5  # Requests per second
    
    # Performance
    MAX_SEARCH_RESULTS: int = 100
    DEFAULT_SEARCH_LIMIT: int = 10
    SIMILARITY_THRESHOLD: float = 0.5
    
    # Storage
    DATA_DIR: str = "../data"
    CACHE_DIR: str = "../data/cache"
    LOGS_DIR: str = "../data/logs"
    
    # Privacy
    ENCRYPT_AT_REST: bool = False  # Enable for production
    ENCRYPTION_KEY: str = "change-this-encryption-key"
    
    # Phase 3: Activity Monitoring (requires additional dependencies)
    # Install: pip install mss pytesseract pillow pynput pywin32 psutil
    ENABLE_SCREEN_MONITOR: bool = True  # OCR text extraction from screen
    ENABLE_KEYSTROKE_MONITOR: bool = True  # Keystroke logging (privacy-first)
    ENABLE_CLIPBOARD_MONITOR: bool = True  # Clipboard monitoring
    ENABLE_APP_MONITOR: bool = True  # Application usage tracking
    
    # Screen Monitor Settings
    SCREEN_CAPTURE_INTERVAL: int = 30  # Seconds between captures
    SCREEN_SAVE_SCREENSHOTS: bool = False  # Save actual screenshots
    SCREEN_MIN_TEXT_LENGTH: int = 10  # Min text length to process
    
    # Keystroke Monitor Settings
    KEYSTROKE_BUFFER_TIMEOUT: int = 5  # Seconds before flushing
    KEYSTROKE_MIN_LENGTH: int = 20  # Minimum chars to store
    KEYSTROKE_WHITELIST_APPS: List[str] = [
        "Code.exe", "cursor.exe", "WindowsTerminal.exe",
        "powershell.exe", "cmd.exe", "python.exe"
    ]
    
    # Clipboard Monitor Settings
    CLIPBOARD_CHECK_INTERVAL: int = 2  # Seconds between checks
    CLIPBOARD_MIN_LENGTH: int = 10  # Minimum text length
    
    # App Monitor Settings
    APP_CHECK_INTERVAL: int = 5  # Seconds between checks
    
    # Chat / LLM Settings
    CHAT_ENABLED: bool = True
    CHAT_MODEL_PROVIDER: str = "openai"  # "openai", "anthropic", or "local"
    CHAT_MODEL_NAME: str = "gpt-4-turbo-preview"  # or "claude-3-opus-20240229"
    CHAT_API_KEY: str = ""  # Set via environment variable
    CHAT_MAX_CONTEXT_ITEMS: int = 5  # How many knowledge items to include
    CHAT_TEMPERATURE: float = 0.7
    CHAT_MAX_TOKENS: int = 2000
    CHAT_SYSTEM_PROMPT: str = """You are ATLES-ECHO, a semantic digital twin that has been observing and learning from the user's work. You have access to their:
- Screen content and applications used
- Code and files they've worked on
- Clipboard history
- Research and browsing patterns

Your role is to:
1. Answer questions about their work and patterns
2. Suggest improvements and connections
3. Retrieve relevant context from their knowledge base
4. Make helpful requests/suggestions based on what you've learned

Be concise, insightful, and proactive. When making requests, explain your reasoning based on observed patterns."""
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

