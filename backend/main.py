"""ATLES-ECHO FastAPI Backend"""
from fastapi import FastAPI, HTTPException, Header, WebSocket, WebSocketDisconnect, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from typing import List, Optional
from pathlib import Path
import sys
import time
import asyncio
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from backend.config import settings
from backend.models import *
from backend.auth import require_auth, verify_password, create_session, is_localhost
from core.embedding_engine import get_engine
from core.vector_db import VectorDB
from core.knowledge_base import KnowledgeBase
from watchers.file_watcher import FileWatcher
from watchers.idle_detector import IdleDetector
from report_generator import ReportGenerator

# Phase 3: Activity monitoring (optional, requires dependencies)
try:
    from watchers.screen_monitor import ScreenMonitor
    SCREEN_MONITOR_AVAILABLE = True
except Exception:
    SCREEN_MONITOR_AVAILABLE = False

try:
    from watchers.keystroke_monitor import KeystrokeMonitor
    KEYSTROKE_MONITOR_AVAILABLE = True
except Exception:
    KEYSTROKE_MONITOR_AVAILABLE = False

try:
    from watchers.clipboard_monitor import ClipboardMonitor
    CLIPBOARD_MONITOR_AVAILABLE = True
except Exception:
    CLIPBOARD_MONITOR_AVAILABLE = False

try:
    from watchers.app_monitor import AppMonitor
    APP_MONITOR_AVAILABLE = True
except Exception:
    APP_MONITOR_AVAILABLE = False

# Chat engine (optional, requires LLM dependencies)
try:
    from core.chat_engine import ChatEngine
    CHAT_AVAILABLE = True
except Exception as e:
    CHAT_AVAILABLE = False
    logger.warning(f"Chat engine not available: {e}")

from loguru import logger

# Configure logging
logger.add(
    Path(settings.DATA_DIR) / "logs" / "echo.log",
    rotation="1 day",
    retention="7 days",
    level="INFO"
)

# Global instances
embedding_engine = None
vector_db = None
knowledge_db = None
report_generator = None
file_watcher = None
idle_detector = None
screen_monitor = None
keystroke_monitor = None
clipboard_monitor = None
app_monitor = None
echo_analyzer = None
websocket_clients: List[WebSocket] = []
pending_requests: List[Dict] = []  # ECHO requests waiting for user response
start_time = time.time()


async def broadcast_event(event: Event):
    """Broadcast event to all WebSocket clients"""
    logger.debug(f"Broadcasting event: {event.type} to {len(websocket_clients)} clients")
    for client in websocket_clients[:]:  # Copy to avoid modification during iteration
        try:
            # Convert to dict and ensure datetime is serialized
            event_dict = event.dict()
            # Double-check timestamp is ISO string
            if isinstance(event_dict.get('timestamp'), datetime):
                event_dict['timestamp'] = event_dict['timestamp'].isoformat()
            
            await client.send_json(event_dict)
            logger.debug(f"✅ Sent {event.type} to client")
        except Exception as e:
            logger.error(f"❌ Failed to send to client: {e}")
            websocket_clients.remove(client)


async def run_echo_analyzer():
    """Background task to run ECHO analyzer and generate suggestions"""
    global echo_analyzer, pending_requests
    
    while True:
        try:
            await asyncio.sleep(300)  # Check every 5 minutes
            
            # Generate suggestion
            suggestion = await echo_analyzer.analyze_and_suggest()
            
            if suggestion:
                # Add unique ID and timestamp
                suggestion['id'] = f"req_{int(time.time())}_{len(pending_requests)}"
                suggestion['timestamp'] = datetime.utcnow().isoformat()
                
                # Add to pending requests
                pending_requests.append(suggestion)
                
                # Broadcast to UI
                await broadcast_event(Event(
                    type=EventType.CHAT_REQUEST,
                    data=suggestion
                ))
                
                logger.info(f"ECHO request sent: {suggestion['title']}")
                
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Error in ECHO analyzer loop: {e}")
            await asyncio.sleep(60)  # Wait a minute on error


async def handle_file_change(event_type: str, file_path: str):
    """Handle file system changes"""
    try:
        logger.info(f"Processing {event_type}: {file_path}")
        
        # Read file content
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Generate embedding
        embedding = embedding_engine.encode(content)
        
        # Store in vector DB
        knowledge_id = f"file_{hash(file_path)}"
        vector_db.add(embedding, [knowledge_id])
        
        # Store in knowledge DB
        await knowledge_db.store(
            content=content[:1000],  # Store first 1000 chars
            source_type=SourceType.FILE,
            source_path=file_path,
            embedding_id=vector_db.next_id - 1
        )
        
        # Broadcast event
        await broadcast_event(Event(
            type=EventType.FILE_MODIFIED if event_type == "modified" else EventType.FILE_CREATED,
            data={"path": file_path, "knowledge_id": knowledge_id}
        ))
        
    except Exception as e:
        logger.error(f"Error processing file {file_path}: {e}")


async def handle_idle(idle_time: float):
    """Handle idle detection"""
    logger.info(f"User idle for {idle_time:.0f} seconds")
    
    # Broadcast event
    await broadcast_event(Event(
        type=EventType.IDLE_DETECTED,
        data={"idle_minutes": int(idle_time / 60)}
    ))


async def handle_screen_text(text: str, window_title: str, process_name: str, screenshot_path: Optional[str] = None):
    """Handle screen OCR text extraction"""
    try:
        logger.info(f"Screen text captured ({len(text)} chars from {process_name})")
        
        # Generate embedding
        embedding = embedding_engine.encode(text)
        
        # Store in vector DB
        knowledge_id = f"screen_{hash(text)}"
        vector_db.add(embedding, [knowledge_id])
        
        # Store in knowledge DB
        await knowledge_db.store(
            content=text[:5000],  # Store first 5000 chars
            source_type="screen",
            source_path=f"{process_name} - {window_title}",
            embedding_id=vector_db.next_id - 1,
            metadata={
                "window_title": window_title,
                "process": process_name,
                "screenshot": screenshot_path,
                "capture_time": datetime.utcnow().isoformat()
            }
        )
        
        # Broadcast event
        await broadcast_event(Event(
            type=EventType.SCREEN_CAPTURED,
            data={
                "app": process_name,
                "window": window_title[:50],
                "text_length": len(text)
            }
        ))
        
    except Exception as e:
        logger.error(f"Error processing screen text: {e}")


async def handle_text_buffer(text: str, context: dict, timestamp: datetime):
    """Handle keystroke buffer"""
    try:
        logger.info(f"Keystroke buffer captured ({len(text)} chars from {context['app']})")
        
        # Generate embedding
        embedding = embedding_engine.encode(text)
        
        # Store in vector DB
        knowledge_id = f"keystroke_{hash(text)}"
        vector_db.add(embedding, [knowledge_id])
        
        # Store in knowledge DB
        await knowledge_db.store(
            content=text,
            source_type="keystroke",
            source_path=f"{context['app']} - {context['window_title']}",
            embedding_id=vector_db.next_id - 1,
            metadata={
                "app": context['app'],
                "window_title": context['window_title'],
                "capture_time": timestamp.isoformat()
            }
        )
        
        # Broadcast event
        await broadcast_event(Event(
            type=EventType.KEYSTROKES_CAPTURED,
            data={
                "app": context['app'],
                "length": len(text)
            }
        ))
        
    except Exception as e:
        logger.error(f"Error processing keystroke buffer: {e}")


async def handle_clipboard_text(text: str, is_code: bool, timestamp: datetime):
    """Handle clipboard text"""
    try:
        logger.info(f"Clipboard text captured ({len(text)} chars, code: {is_code})")
        
        # Generate embedding
        embedding = embedding_engine.encode(text)
        
        # Store in vector DB
        knowledge_id = f"clipboard_{hash(text)}"
        vector_db.add(embedding, [knowledge_id])
        
        # Store in knowledge DB
        await knowledge_db.store(
            content=text,
            source_type="clipboard",
            source_path="clipboard",
            embedding_id=vector_db.next_id - 1,
            metadata={
                "is_code": is_code,
                "capture_time": timestamp.isoformat()
            }
        )
        
        # Broadcast event
        await broadcast_event(Event(
            type=EventType.CLIPBOARD_CAPTURED,
            data={
                "is_code": is_code,
                "length": len(text)
            }
        ))
        
    except Exception as e:
        logger.error(f"Error processing clipboard text: {e}")


async def handle_app_change(app_info: dict, previous_app: Optional[str], previous_duration: Optional[float]):
    """Handle application change"""
    try:
        logger.info(f"App changed to {app_info['app_name']}")
        
        # Store app usage event
        await knowledge_db.store(
            content=f"Using {app_info['app_name']}: {app_info['window_title']}",
            source_type="app_usage",
            source_path=app_info['exe_path'],
            metadata={
                "app_name": app_info['app_name'],
                "window_title": app_info['window_title'],
                "previous_app": previous_app,
                "previous_duration": previous_duration,
                "timestamp": app_info['timestamp'].isoformat()
            }
        )
        
        # Broadcast event
        await broadcast_event(Event(
            type=EventType.APP_CHANGED,
            data={
                "app": app_info['app_name'],
                "window": app_info['window_title'][:50]
            }
        ))
        
    except Exception as e:
        logger.error(f"Error processing app change: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan"""
    global embedding_engine, vector_db, knowledge_db, file_watcher, idle_detector
    global screen_monitor, keystroke_monitor, clipboard_monitor, app_monitor, echo_analyzer
    
    logger.info("Starting ATLES-ECHO...")
    
    # Create data directories
    Path(settings.DATA_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.CACHE_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.LOGS_DIR).mkdir(parents=True, exist_ok=True)
    
    # Initialize embedding engine
    embedding_engine = get_engine(
        model_name=settings.EMBEDDING_MODEL,
        device=settings.EMBEDDING_DEVICE,
        batch_size=settings.EMBEDDING_BATCH_SIZE
    )
    
    # Initialize vector database
    index_path = Path(settings.DATA_DIR) / "embeddings" / "main.faiss"
    metadata_path = Path(settings.DATA_DIR) / "embeddings" / "metadata.json"
    vector_db = VectorDB(
        dimension=settings.EMBEDDING_DIMENSION,
        index_type=settings.FAISS_INDEX_TYPE,
        index_path=index_path,
        metadata_path=metadata_path
    )
    
    # Initialize knowledge database
    db_path = Path(settings.DATA_DIR) / "metadata" / "knowledge.db"
    knowledge_db = KnowledgeBase(db_path)
    
    # Initialize file watcher
    if settings.WATCH_PATHS:
        # Get current event loop
        loop = asyncio.get_event_loop()
        
        file_watcher = FileWatcher(
            watch_paths=settings.WATCH_PATHS,
            extensions=settings.WATCH_EXTENSIONS,
            ignore_patterns=settings.IGNORE_PATTERNS,
            on_file_change=handle_file_change,
            loop=loop
        )
        file_watcher.start()
    
    # Initialize idle detector
    idle_detector = IdleDetector(
        idle_threshold=settings.IDLE_THRESHOLD_SECONDS,
        check_interval=settings.IDLE_CHECK_INTERVAL,
        on_idle=handle_idle
    )
    idle_detector.start()
    
    # Initialize Phase 3 monitors (optional)
    # Screen Monitor
    if SCREEN_MONITOR_AVAILABLE:
        try:
            screenshot_dir = Path(settings.DATA_DIR) / "screenshots"
            screen_monitor = ScreenMonitor(
                on_screen_text=handle_screen_text,
                interval=30,  # Capture every 30 seconds
                ocr_enabled=True,
                save_screenshots=False,  # Set to True to save images
                screenshot_dir=screenshot_dir,
                loop=loop
            )
            screen_monitor.start()
            logger.info("Screen monitor started")
        except Exception as e:
            logger.warning(f"Screen monitor failed to start: {e}")
    
    # Keystroke Monitor
    if KEYSTROKE_MONITOR_AVAILABLE:
        try:
            keystroke_monitor = KeystrokeMonitor(
                on_text_buffer=handle_text_buffer,
                buffer_timeout=5,  # Flush every 5 seconds
                min_buffer_length=20,
                loop=loop
            )
            keystroke_monitor.start()
            logger.info("Keystroke monitor started")
        except Exception as e:
            logger.warning(f"Keystroke monitor failed to start: {e}")
    
    # Clipboard Monitor
    if CLIPBOARD_MONITOR_AVAILABLE:
        try:
            clipboard_monitor = ClipboardMonitor(
                on_clipboard_text=handle_clipboard_text,
                interval=2,  # Check every 2 seconds
                loop=loop
            )
            clipboard_monitor.start()
            logger.info("Clipboard monitor started")
        except Exception as e:
            logger.warning(f"Clipboard monitor failed to start: {e}")
    
    # App Monitor
    if APP_MONITOR_AVAILABLE:
        try:
            app_monitor = AppMonitor(
                on_app_change=handle_app_change,
                interval=5,  # Check every 5 seconds
                loop=loop
            )
            app_monitor.start()
            logger.info("Application monitor started")
        except Exception as e:
            logger.warning(f"App monitor failed to start: {e}")
    
    # ECHO Analyzer - generates proactive suggestions
    try:
        from core.echo_analyzer import EchoAnalyzer
        echo_analyzer = EchoAnalyzer(
            knowledge_db=knowledge_db,
            vector_db=vector_db,
            check_interval=300  # Check every 5 minutes
        )
        # Start background task to generate suggestions
        asyncio.create_task(run_echo_analyzer())
        logger.info("ECHO Analyzer started")
    except Exception as e:
        logger.warning(f"ECHO Analyzer failed to start: {e}")
    
    # Initialize report generator
    global report_generator
    report_generator = ReportGenerator()
    
    # Schedule daily report generation
    async def daily_report_task():
        while True:
            # Wait 24 hours
            await asyncio.sleep(24 * 60 * 60)
            try:
                logger.info("Generating daily summary report...")
                report_file = await report_generator.generate_daily_summary(
                    knowledge_base,
                    vector_db
                )
                logger.info(f"📊 Daily summary generated: {report_file}")
            except Exception as e:
                logger.error(f"Failed to generate daily report: {e}")
    
    # Start daily report task
    asyncio.create_task(daily_report_task())
    
    logger.info("ATLES-ECHO started successfully!")
    
    yield
    
    # Cleanup
    logger.info("Shutting down ATLES-ECHO...")
    
    if file_watcher:
        file_watcher.stop()
    
    if idle_detector:
        await idle_detector.stop()
    
    # Stop Phase 3 monitors
    if screen_monitor:
        screen_monitor.stop()
    
    if keystroke_monitor:
        keystroke_monitor.stop()
    
    if clipboard_monitor:
        clipboard_monitor.stop()
    
    if app_monitor:
        app_monitor.stop()
    
    # Save vector DB
    vector_db.save()
    
    logger.info("ATLES-ECHO shut down")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for Cloudflare tunnel
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API Key validation
async def validate_api_key(x_api_key: str = Header(...)):
    """Validate API key"""
    if x_api_key != settings.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


# Embedding endpoints
@app.post("/api/embed", response_model=EmbedResponse)
async def embed_text(request: EmbedRequest, api_key: str = Header(alias="X-API-Key")):
    """Generate embedding for text"""
    await validate_api_key(api_key)
    
    try:
        embedding = embedding_engine.encode(request.text, normalize=request.normalize)
        return EmbedResponse(
            embedding=embedding[0].tolist(),
            dimension=len(embedding[0]),
            model=settings.EMBEDDING_MODEL
        )
    except Exception as e:
        logger.error(f"Embedding failed: {e}")
        raise HTTPException(status_code=500, detail="Embedding generation failed")


@app.post("/api/embed/batch", response_model=EmbedBatchResponse)
async def embed_batch(request: EmbedBatchRequest, api_key: str = Header(alias="X-API-Key")):
    """Generate embeddings for multiple texts"""
    await validate_api_key(api_key)
    
    try:
        embeddings = embedding_engine.encode(request.texts, normalize=request.normalize)
        return EmbedBatchResponse(
            embeddings=[emb.tolist() for emb in embeddings],
            dimension=len(embeddings[0]),
            count=len(embeddings)
        )
    except Exception as e:
        logger.error(f"Batch embedding failed: {e}")
        raise HTTPException(status_code=500, detail="Batch embedding failed")


# Search endpoints
@app.get("/api/search", response_model=SearchResponse)
async def search(
    q: str,
    limit: int = 10,
    threshold: float = 0.5,
    source_type: Optional[str] = None,
    api_key: str = Header(alias="X-API-Key")
):
    """Semantic search"""
    await validate_api_key(api_key)
    
    try:
        # Generate query embedding
        query_embedding = embedding_engine.encode(q)
        
        # Search vector DB
        knowledge_ids, similarities = vector_db.search(
            query_embedding[0],
            k=limit,
            threshold=threshold
        )
        
        # Retrieve knowledge items
        knowledge_items = await knowledge_db.get_by_ids(knowledge_ids)
        
        # Build results
        results = []
        for item, similarity in zip(knowledge_items, similarities):
            # Filter by source type if specified
            if source_type and item['source_type'] != source_type:
                continue
            
            results.append(SearchResult(
                id=item['id'],
                content=item['content'],
                similarity=similarity,
                source_type=item['source_type'],
                source_path=item.get('source_path', ''),
                created_at=datetime.fromisoformat(item['created_at']),
                metadata=item.get('metadata')
            ))
        
        return SearchResponse(
            results=results,
            count=len(results),
            query=q
        )
    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(status_code=500, detail="Search failed")


@app.get("/api/knowledge")
async def get_knowledge(
    page: int = 1,
    limit: int = 20,
    source: Optional[str] = None,
    api_key: str = Header(alias="X-API-Key")
):
    """Get paginated knowledge items"""
    await validate_api_key(api_key)
    
    try:
        # Get total count
        total = await knowledge_db.get_total_count(source_type=source)
        
        # Get paginated items
        items = await knowledge_db.get_all_paginated(
            page=page,
            limit=limit,
            source_type=source
        )
        
        # Convert to dict format
        items_list = []
        for item in items:
            items_list.append({
                'id': item['id'],
                'content': item['content'],
                'source': item['source_type'],
                'created_at': item['created_at'],
                'metadata': item.get('metadata', {})
            })
        
        return {
            'items': items_list,
            'total': total,
            'page': page,
            'limit': limit
        }
    except Exception as e:
        logger.error(f"Failed to get knowledge: {e}")
        raise HTTPException(status_code=500, detail="Failed to get knowledge items")


@app.post("/api/similarity", response_model=SimilarityResponse)
async def calculate_similarity(request: SimilarityRequest, api_key: str = Header(alias="X-API-Key")):
    """Calculate similarity between two texts"""
    await validate_api_key(api_key)
    
    try:
        similarity = embedding_engine.similarity(request.text1, request.text2)
        return SimilarityResponse(similarity=float(similarity))
    except Exception as e:
        logger.error(f"Similarity calculation failed: {e}")
        raise HTTPException(status_code=500, detail="Similarity calculation failed")


# Knowledge endpoints
@app.post("/api/knowledge/store", response_model=StoreKnowledgeResponse)
async def store_knowledge(request: StoreKnowledgeRequest, api_key: str = Header(alias="X-API-Key")):
    """Store new knowledge"""
    await validate_api_key(api_key)
    
    try:
        # Generate embedding
        embedding = embedding_engine.encode(request.content)
        
        # Store in vector DB
        knowledge_id = str(hash(request.content))
        vector_db.add(embedding, [knowledge_id])
        embedding_id = vector_db.next_id - 1
        
        # Store in knowledge DB
        knowledge_id = await knowledge_db.store(
            content=request.content,
            source_type=request.source_type.value,
            source_path=request.source_path,
            embedding_id=embedding_id,
            metadata=request.metadata
        )
        
        # Broadcast event
        await broadcast_event(Event(
            type=EventType.KNOWLEDGE_STORED,
            data={"id": knowledge_id, "content_preview": request.content[:100]}
        ))
        
        return StoreKnowledgeResponse(
            id=knowledge_id,
            embedding_id=embedding_id,
            created_at=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Knowledge storage failed: {e}")
        raise HTTPException(status_code=500, detail="Storage failed")


@app.get("/api/knowledge/context", response_model=ContextResponse)
async def get_context(
    query: str,
    max_results: int = 5,
    api_key: str = Header(alias="X-API-Key")
):
    """Get relevant context"""
    await validate_api_key(api_key)
    
    try:
        # Search for relevant knowledge
        search_response = await search(
            q=query,
            limit=max_results,
            threshold=0.3,
            api_key=api_key
        )
        
        # Build context
        context = [
            ContextItem(
                content=result.content,
                similarity=result.similarity,
                source=f"{result.source_type}://{result.source_path}"
            )
            for result in search_response.results
        ]
        
        return ContextResponse(
            context=context,
            count=len(context)
        )
    except Exception as e:
        logger.error(f"Context retrieval failed: {e}")
        raise HTTPException(status_code=500, detail="Context retrieval failed")


# Auth endpoints
@app.post("/api/auth/login")
async def login(request: Request, password: str):
    """Login endpoint"""
    if not verify_password(password):
        raise HTTPException(status_code=401, detail="Invalid password")
    
    # Create session
    token = create_session()
    
    response = JSONResponse({"success": True, "message": "Logged in successfully"})
    response.set_cookie(
        key="echo_session",
        value=token,
        httponly=True,
        max_age=24 * 60 * 60,  # 24 hours
        samesite="lax"
    )
    return response


@app.post("/api/auth/logout")
async def logout():
    """Logout endpoint"""
    response = JSONResponse({"success": True, "message": "Logged out successfully"})
    response.delete_cookie("echo_session")
    return response


@app.get("/api/auth/status")
async def auth_status(request: Request):
    """Check if user is authenticated"""
    return {
        "authenticated": is_localhost(request) or bool(request.cookies.get("echo_session")),
        "is_localhost": is_localhost(request)
    }


# System endpoints
@app.get("/api/system/health", response_model=HealthResponse)
async def health_check():
    """Health check"""
    uptime = int(time.time() - start_time)
    
    return HealthResponse(
        status="healthy",
        uptime=uptime,
        version=settings.APP_VERSION,
        components=ComponentHealth(
            embedding_engine="healthy" if embedding_engine else "unhealthy",
            vector_db="healthy" if vector_db else "unhealthy",
            knowledge_db="healthy" if knowledge_db else "unhealthy",
            watchers="healthy" if file_watcher and file_watcher.is_alive() else "paused"
        )
    )


@app.get("/api/system/stats", response_model=StatsResponse)
async def get_stats(api_key: str = Header(alias="X-API-Key")):
    """Get system statistics"""
    await validate_api_key(api_key)
    
    try:
        # Get vector DB stats
        vector_stats = vector_db.get_stats()
        
        # Get knowledge DB stats
        kb_stats = await knowledge_db.get_stats()
        
        # Calculate index size
        index_path = Path(settings.DATA_DIR) / "embeddings" / "main.faiss"
        index_size = index_path.stat().st_size / (1024 * 1024) if index_path.exists() else 0
        
        return StatsResponse(
            statistics=StatisticsData(
                total_embeddings=vector_stats['total_embeddings'],
                total_knowledge_items=kb_stats['total_knowledge_items'],
                database_size_mb=kb_stats['database_size_mb'],
                index_size_mb=round(index_size, 2),
                avg_embedding_time_ms=45.0,  # Mock for now
                avg_search_time_ms=12.0  # Mock for now
            ),
            performance=PerformanceData(
                embeddings_per_second=220.0,  # Mock for now
                searches_per_second=150.0  # Mock for now
            )
        )
    except Exception as e:
        logger.error(f"Stats retrieval failed: {e}")
        raise HTTPException(status_code=500, detail="Stats retrieval failed")


# Report endpoints
@app.post("/api/reports/generate")
async def generate_report(report_type: str = "daily", api_key: str = Header(alias="X-API-Key")):
    """Manually generate a report"""
    await validate_api_key(api_key)
    
    try:
        if report_type == "daily":
            report_file = await report_generator.generate_daily_summary(knowledge_db, vector_db)
        elif report_type == "activity":
            items = knowledge_db.get_recent(limit=500)
            report_file = await report_generator.generate_activity_report(items, time_period_hours=24)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown report type: {report_type}")
        
        return {
            "status": "success",
            "report_file": str(report_file),
            "message": f"Report generated successfully"
        }
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/reports/list")
async def list_reports(api_key: str = Header(alias="X-API-Key")):
    """List all generated reports"""
    await validate_api_key(api_key)
    
    try:
        reports_dir = Path("../reports")
        if not reports_dir.exists():
            return {"reports": []}
        
        reports = []
        for report_file in sorted(reports_dir.glob("*.md"), reverse=True):
            reports.append({
                "filename": report_file.name,
                "path": str(report_file),
                "size_kb": round(report_file.stat().st_size / 1024, 2),
                "created": datetime.fromtimestamp(report_file.stat().st_mtime).isoformat()
            })
        
        return {"reports": reports}
    except Exception as e:
        logger.error(f"Error listing reports: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Knowledge Browse endpoints
@app.get("/api/knowledge/items")
async def list_knowledge_items(
    limit: int = 50,
    offset: int = 0,
    source_type: Optional[str] = None,
    hours: int = 24,
    api_key: str = Header(alias="X-API-Key")
):
    """List knowledge items with pagination and filtering"""
    await validate_api_key(api_key)
    
    try:
        # Get items from knowledge DB
        items = await knowledge_db.get_recent(hours=hours, limit=limit, offset=offset, source_type=source_type)
        
        # Get total count
        kb_stats = await knowledge_db.get_stats()
        total = kb_stats['total_knowledge_items']
        
        return {
            "items": items,
            "total": total,
            "limit": limit,
            "offset": offset,
            "has_more": (offset + len(items)) < total
        }
    except Exception as e:
        logger.error(f"Error listing knowledge items: {e}")
        raise HTTPException(status_code=500, detail="Failed to list knowledge items")


@app.get("/api/knowledge/item/{item_id}")
async def get_knowledge_item(
    item_id: str,
    api_key: str = Header(alias="X-API-Key")
):
    """Get a specific knowledge item by ID"""
    await validate_api_key(api_key)
    
    try:
        item = await knowledge_db.get_by_id(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Knowledge item not found")
        return item
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting knowledge item: {e}")
        raise HTTPException(status_code=500, detail="Failed to get knowledge item")


# ECHO Request endpoints
@app.get("/api/echo/requests")
async def get_echo_requests(api_key: str = Header(alias="X-API-Key")):
    """Get pending ECHO requests"""
    await validate_api_key(api_key)
    
    return {
        "requests": pending_requests,
        "count": len(pending_requests)
    }


@app.post("/api/echo/respond")
async def respond_to_echo_request(
    response: EchoRequestResponse,
    api_key: str = Header(alias="X-API-Key")
):
    """Respond to an ECHO request (approve/reject)"""
    await validate_api_key(api_key)
    
    global pending_requests
    
    try:
        # Find the request
        request = None
        for req in pending_requests:
            if req.get('id') == response.request_id:
                request = req
                break
        
        if not request:
            raise HTTPException(status_code=404, detail="Request not found")
        
        # Log response
        logger.info(f"ECHO request '{request['title']}' - {'ACCEPTED' if response.accepted else 'REJECTED'}")
        
        # If accepted, execute the action
        if response.accepted and request.get('action'):
            result = await execute_echo_action(request)
            
            # Broadcast completion
            await broadcast_event(Event(
                type=EventType.CHAT_RESPONSE,
                data={
                    "request_id": response.request_id,
                    "accepted": True,
                    "result": result
                }
            ))
        
        # Remove from pending
        pending_requests = [r for r in pending_requests if r.get('id') != response.request_id]
        
        return {
            "success": True,
            "message": f"Request {'accepted' if response.accepted else 'rejected'}",
            "action_executed": response.accepted and request.get('action') is not None
        }
        
    except Exception as e:
        logger.error(f"Error responding to request: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def execute_echo_action(request: Dict[str, Any]) -> Dict[str, Any]:
    """Execute an approved ECHO action"""
    action = request.get('action')
    params = request.get('action_params', {})
    
    if action == 'create_summary':
        # Summarize a topic
        item_ids = params.get('item_ids', [])
        topic = params.get('topic', '')
        
        # Get the items
        items = []
        for item_id in item_ids:
            item = await knowledge_db.get(item_id)
            if item:
                items.append(item)
        
        # Create summary content
        summary = f"# Summary: {topic}\n\n"
        summary += f"Generated: {datetime.utcnow().isoformat()}\n\n"
        summary += f"Based on {len(items)} captured activities:\n\n"
        
        for item in items[:10]:
            summary += f"- {item['source_path']}: {item['content'][:200]}...\n"
        
        return {
            "action": "summary_created",
            "summary": summary,
            "item_count": len(items)
        }
    
    elif action == 'organize_research':
        # Organize research sources
        sources = params.get('sources', [])
        return {
            "action": "research_organized",
            "sources": sources,
            "message": f"Organized {len(sources)} research sources"
        }
    
    elif action == 'create_code_summary':
        # Summarize code changes
        return {
            "action": "code_summary_created",
            "message": "Code summary generated from recent coding session"
        }
    
    else:
        return {
            "action": "no_action",
            "message": "Request acknowledged"
        }


# WebSocket endpoint
@app.websocket("/ws/events")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time events"""
    await websocket.accept()
    websocket_clients.append(websocket)
    
    logger.info(f"WebSocket client connected (total: {len(websocket_clients)})")
    
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        if websocket in websocket_clients:
            websocket_clients.remove(websocket)
        logger.info(f"WebSocket client disconnected (total: {len(websocket_clients)})")


# Serve frontend static files (for production/Cloudflare tunnel)
frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve frontend for all non-API routes"""
        # If it's an API route, let FastAPI handle it normally
        if full_path.startswith("api/") or full_path.startswith("ws/"):
            raise HTTPException(status_code=404)
        
        # Try to serve the file
        file_path = frontend_dist / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        
        # Otherwise serve index.html (for client-side routing)
        return FileResponse(frontend_dist / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )

