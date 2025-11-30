"""Pydantic models for API requests/responses"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class SourceType(str, Enum):
    """Source type for knowledge"""
    FILE = "file"
    WEB = "web"
    CONVERSATION = "conversation"
    MANUAL = "manual"


# Embedding Models
class EmbedRequest(BaseModel):
    """Single text embedding request"""
    text: str = Field(..., min_length=1, max_length=10000)
    normalize: bool = True


class EmbedBatchRequest(BaseModel):
    """Batch text embedding request"""
    texts: List[str] = Field(..., min_items=1, max_items=100)
    normalize: bool = True


class EmbedFileRequest(BaseModel):
    """File embedding request"""
    file_path: str
    chunk_size: int = 512
    overlap: int = 50


class EmbedResponse(BaseModel):
    """Single embedding response"""
    embedding: List[float]
    dimension: int
    model: str


class EmbedBatchResponse(BaseModel):
    """Batch embedding response"""
    embeddings: List[List[float]]
    dimension: int
    count: int


class EmbedFileResponse(BaseModel):
    """File embedding response"""
    knowledge_ids: List[str]
    chunk_count: int
    file_path: str


# Search Models
class SearchRequest(BaseModel):
    """Search request"""
    query: str = Field(..., min_length=1)
    limit: int = Field(10, ge=1, le=100)
    threshold: float = Field(0.5, ge=0.0, le=1.0)
    source_type: Optional[SourceType] = None


class SearchResult(BaseModel):
    """Single search result"""
    id: str
    content: str
    similarity: float
    source_type: SourceType
    source_path: str
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class SearchResponse(BaseModel):
    """Search response"""
    results: List[SearchResult]
    count: int
    query: str


class SimilarityRequest(BaseModel):
    """Similarity comparison request"""
    text1: str
    text2: str


class SimilarityResponse(BaseModel):
    """Similarity comparison response"""
    similarity: float
    method: str = "cosine"


# Knowledge Models
class StoreKnowledgeRequest(BaseModel):
    """Store knowledge request"""
    content: str = Field(..., min_length=1)
    source_type: SourceType = SourceType.MANUAL
    source_path: str = ""
    metadata: Optional[Dict[str, Any]] = None


class StoreKnowledgeResponse(BaseModel):
    """Store knowledge response"""
    id: str
    embedding_id: int
    created_at: datetime


class KnowledgeItem(BaseModel):
    """Knowledge item"""
    id: str
    content: str
    source_type: SourceType
    source_path: str
    created_at: datetime
    updated_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class ContextRequest(BaseModel):
    """Context retrieval request"""
    query: str
    max_results: int = Field(5, ge=1, le=20)


class ContextItem(BaseModel):
    """Single context item"""
    content: str
    similarity: float
    source: str


class ContextResponse(BaseModel):
    """Context response"""
    context: List[ContextItem]
    count: int


# Profile Models
class InterestItem(BaseModel):
    """User interest"""
    topic: str
    weight: float
    last_updated: datetime


class InterestsResponse(BaseModel):
    """User interests response"""
    interests: List[InterestItem]
    embedding: List[float]
    last_updated: datetime


class PatternsResponse(BaseModel):
    """Usage patterns response"""
    patterns: Dict[str, Any]
    statistics: Dict[str, Any]


class UpdateProfileRequest(BaseModel):
    """Update profile request"""
    interests: Optional[List[str]] = None
    watch_paths: Optional[List[str]] = None
    whitelist_domains: Optional[List[str]] = None


class UpdateProfileResponse(BaseModel):
    """Update profile response"""
    success: bool
    updated_at: datetime


# System Models
class ComponentHealth(BaseModel):
    """Component health status"""
    embedding_engine: str
    vector_db: str
    knowledge_db: str
    watchers: str


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    uptime: int
    version: str
    components: ComponentHealth


class StatisticsData(BaseModel):
    """Statistics data"""
    total_embeddings: int
    total_knowledge_items: int
    database_size_mb: float
    index_size_mb: float
    avg_embedding_time_ms: float
    avg_search_time_ms: float


class PerformanceData(BaseModel):
    """Performance metrics"""
    embeddings_per_second: float
    searches_per_second: float


class StatsResponse(BaseModel):
    """Statistics response"""
    statistics: StatisticsData
    performance: PerformanceData


class PauseRequest(BaseModel):
    """Pause watchers request"""
    duration_minutes: int = Field(60, ge=1, le=1440)


class PauseResponse(BaseModel):
    """Pause response"""
    success: bool
    paused_until: datetime


class ResumeResponse(BaseModel):
    """Resume response"""
    success: bool
    resumed_at: datetime


# Event Models
class EventType(str, Enum):
    """WebSocket event types"""
    FILE_CREATED = "file.created"
    FILE_MODIFIED = "file.modified"
    FILE_DELETED = "file.deleted"
    KNOWLEDGE_STORED = "knowledge.stored"
    IDLE_DETECTED = "idle.detected"
    SEARCH_PERFORMED = "search.performed"
    # Phase 3 events
    SCREEN_CAPTURED = "screen.captured"
    KEYSTROKE_CAPTURED = "keystroke.captured"
    CLIPBOARD_CAPTURED = "clipboard.captured"
    APP_CHANGED = "app.changed"
    # Chat events
    CHAT_MESSAGE = "chat.message"
    CHAT_RESPONSE = "chat.response"
    CHAT_REQUEST = "chat.request"


class Event(BaseModel):
    """WebSocket event"""
    type: EventType
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    def dict(self, **kwargs):
        """Override dict() to serialize datetime to ISO format for JSON"""
        data = super().model_dump(**kwargs)
        # Convert datetime to ISO string for JSON serialization
        if 'timestamp' in data and isinstance(data['timestamp'], datetime):
            data['timestamp'] = data['timestamp'].isoformat()
        return data


# Chat Models
class ChatRole(str, Enum):
    """Chat message role"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    """Chat message"""
    role: ChatRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    context_used: Optional[List[str]] = None


class ChatRequest(BaseModel):
    """Chat request"""
    message: str = Field(..., min_length=1, max_length=5000)
    include_context: bool = True
    max_context_items: int = Field(5, ge=0, le=20)


class ChatResponse(BaseModel):
    """Chat response"""
    message: str
    context_items: List[ContextItem]
    model: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatHistoryResponse(BaseModel):
    """Chat history response"""
    messages: List[ChatMessage]
    count: int


class EchoRequest(BaseModel):
    """Request from ECHO to user"""
    request_type: str  # "suggestion", "question", "action"
    title: str
    description: str
    reasoning: str
    related_context: List[str]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class EchoRequestResponse(BaseModel):
    """User response to ECHO request"""
    request_id: str
    accepted: bool
    feedback: Optional[str] = None


# Error Models
class ErrorDetail(BaseModel):
    """Error detail"""
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Error response"""
    error: ErrorDetail

