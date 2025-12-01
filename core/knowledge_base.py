"""Knowledge base using SQLite"""
import sqlite3
import aiosqlite
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime
import json
import uuid
from loguru import logger


class KnowledgeBase:
    """SQLite-based knowledge base"""
    
    def __init__(self, db_path: Path):
        """Initialize knowledge base
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        self._init_db()
        
        logger.info(f"KnowledgeBase initialized at {db_path}")
    
    def _init_db(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Knowledge table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                embedding_id INTEGER,
                source_type TEXT NOT NULL,
                source_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT
            )
        """)
        
        # Interests table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interests (
                id TEXT PRIMARY KEY,
                topic TEXT NOT NULL UNIQUE,
                weight REAL DEFAULT 0.0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Relationships table (knowledge graph)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS relationships (
                id TEXT PRIMARY KEY,
                knowledge_id_1 TEXT NOT NULL,
                knowledge_id_2 TEXT NOT NULL,
                relationship_type TEXT,
                strength REAL DEFAULT 0.5,
                FOREIGN KEY (knowledge_id_1) REFERENCES knowledge(id),
                FOREIGN KEY (knowledge_id_2) REFERENCES knowledge(id)
            )
        """)
        
        # Indexes for performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_knowledge_source_type 
            ON knowledge(source_type)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_knowledge_created_at 
            ON knowledge(created_at)
        """)
        
        conn.commit()
        conn.close()
    
    async def store(
        self,
        content: str,
        source_type: str,
        source_path: str = "",
        embedding_id: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Store knowledge item
        
        Args:
            content: Knowledge content
            source_type: Type of source (file, web, etc.)
            source_path: Path to source
            embedding_id: FAISS embedding ID
            metadata: Additional metadata
            
        Returns:
            Knowledge ID
        """
        knowledge_id = str(uuid.uuid4())
        metadata_json = json.dumps(metadata) if metadata else None
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO knowledge 
                (id, content, embedding_id, source_type, source_path, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (knowledge_id, content, embedding_id, source_type, source_path, metadata_json))
            await db.commit()
        
        logger.debug(f"Stored knowledge: {knowledge_id[:8]}... ({source_type})")
        return knowledge_id
    
    async def get(self, knowledge_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve knowledge item
        
        Args:
            knowledge_id: Knowledge ID
            
        Returns:
            Knowledge dict or None
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM knowledge WHERE id = ?",
                (knowledge_id,)
            ) as cursor:
                row = await cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    async def get_by_ids(self, knowledge_ids: List[str]) -> List[Dict[str, Any]]:
        """Retrieve multiple knowledge items
        
        Args:
            knowledge_ids: List of knowledge IDs
            
        Returns:
            List of knowledge dicts
        """
        if not knowledge_ids:
            return []
        
        placeholders = ','.join('?' * len(knowledge_ids))
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                f"SELECT * FROM knowledge WHERE id IN ({placeholders})",
                knowledge_ids
            ) as cursor:
                rows = await cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    async def get_total_count(self, source_type: Optional[str] = None) -> int:
        """Get total count of knowledge items
        
        Args:
            source_type: Filter by source type (optional)
            
        Returns:
            Total count of items
        """
        async with aiosqlite.connect(self.db_path) as db:
            if source_type:
                async with db.execute(
                    "SELECT COUNT(*) as count FROM knowledge WHERE source_type = ?",
                    (source_type,)
                ) as cursor:
                    row = await cursor.fetchone()
            else:
                async with db.execute("SELECT COUNT(*) as count FROM knowledge") as cursor:
                    row = await cursor.fetchone()
        
        return row[0] if row else 0
    
    async def get_all_paginated(
        self,
        page: int = 1,
        limit: int = 20,
        source_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get paginated knowledge items
        
        Args:
            page: Page number (1-indexed)
            limit: Items per page
            source_type: Filter by source type (optional)
            
        Returns:
            List of knowledge items
        """
        offset = (page - 1) * limit
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            
            if source_type:
                async with db.execute(
                    "SELECT * FROM knowledge WHERE source_type = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (source_type, limit, offset)
                ) as cursor:
                    rows = await cursor.fetchall()
            else:
                async with db.execute(
                    "SELECT * FROM knowledge ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (limit, offset)
                ) as cursor:
                    rows = await cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    async def search(
        self,
        source_type: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Search knowledge items
        
        Args:
            source_type: Filter by source type
            limit: Max results
            
        Returns:
            List of knowledge dicts
        """
        query = "SELECT * FROM knowledge"
        params = []
        
        if source_type:
            query += " WHERE source_type = ?"
            params.append(source_type)
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    async def get_recent(self, hours: int = 1, limit: int = 100, offset: int = 0, source_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get recent knowledge items
        
        Args:
            hours: How many hours back to look
            limit: Max results
            offset: Offset for pagination
            source_type: Filter by source type (optional)
            
        Returns:
            List of recent knowledge dicts
        """
        from datetime import datetime, timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        cutoff_str = cutoff.isoformat()
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            
            if source_type:
                async with db.execute(
                    "SELECT * FROM knowledge WHERE created_at >= ? AND source_type = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (cutoff_str, source_type, limit, offset)
                ) as cursor:
                    rows = await cursor.fetchall()
            else:
                async with db.execute(
                    "SELECT * FROM knowledge WHERE created_at >= ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (cutoff_str, limit, offset)
                ) as cursor:
                    rows = await cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    async def get_by_id(self, knowledge_id: str) -> Optional[Dict[str, Any]]:
        """Get knowledge item by ID
        
        Args:
            knowledge_id: Knowledge item ID
            
        Returns:
            Knowledge dict or None
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM knowledge WHERE id = ?",
                (knowledge_id,)
            ) as cursor:
                row = await cursor.fetchone()
        
        return dict(row) if row else None
    
    async def get_by_embedding_id(self, embedding_id: int) -> Optional[Dict[str, Any]]:
        """Get knowledge item by embedding ID
        
        Args:
            embedding_id: Embedding ID
            
        Returns:
            Knowledge dict or None
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM knowledge WHERE embedding_id = ?",
                (embedding_id,)
            ) as cursor:
                row = await cursor.fetchone()
        
        return dict(row) if row else None
    
    async def delete(self, knowledge_id: str) -> bool:
        """Delete knowledge item
        
        Args:
            knowledge_id: Knowledge ID
            
        Returns:
            True if deleted
        """
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "DELETE FROM knowledge WHERE id = ?",
                (knowledge_id,)
            )
            await db.commit()
            return cursor.rowcount > 0
    
    async def update_interest(
        self,
        topic: str,
        weight: float
    ):
        """Update user interest
        
        Args:
            topic: Interest topic
            weight: Interest weight (0-1)
        """
        interest_id = str(uuid.uuid4())
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO interests (id, topic, weight, last_updated)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(topic) DO UPDATE SET
                    weight = ?,
                    last_updated = CURRENT_TIMESTAMP
            """, (interest_id, topic, weight, weight))
            await db.commit()
    
    async def get_interests(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get user interests
        
        Args:
            limit: Max results
            
        Returns:
            List of interest dicts
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("""
                SELECT topic, weight, last_updated 
                FROM interests 
                ORDER BY weight DESC 
                LIMIT ?
            """, (limit,)) as cursor:
                rows = await cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get database statistics
        
        Returns:
            Stats dict
        """
        async with aiosqlite.connect(self.db_path) as db:
            # Total knowledge items
            async with db.execute("SELECT COUNT(*) FROM knowledge") as cursor:
                total = (await cursor.fetchone())[0]
            
            # By source type
            async with db.execute("""
                SELECT source_type, COUNT(*) as count 
                FROM knowledge 
                GROUP BY source_type
            """) as cursor:
                by_type = {row[0]: row[1] for row in await cursor.fetchall()}
            
            # Database size
            db_size = self.db_path.stat().st_size / (1024 * 1024)  # MB
        
        return {
            "total_knowledge_items": total,
            "by_source_type": by_type,
            "database_size_mb": round(db_size, 2)
        }

