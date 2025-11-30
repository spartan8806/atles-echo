"""Python client for ATLES-ECHO API"""
import httpx
from typing import List, Dict, Any, Optional
import numpy as np


class EchoClient:
    """Python client for ATLES-ECHO"""
    
    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        api_key: str = "dev-api-key-change-in-production"
    ):
        """Initialize ECHO client
        
        Args:
            base_url: Base URL of ECHO API
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip('/')
        self.headers = {"X-API-Key": api_key}
        self.client = httpx.Client(base_url=self.base_url, headers=self.headers)
    
    def embed(self, text: str, normalize: bool = True) -> np.ndarray:
        """Generate embedding for text
        
        Args:
            text: Text to embed
            normalize: Whether to normalize embedding
            
        Returns:
            Embedding vector
        """
        response = self.client.post(
            "/api/embed",
            json={"text": text, "normalize": normalize}
        )
        response.raise_for_status()
        return np.array(response.json()["embedding"])
    
    def embed_batch(self, texts: List[str], normalize: bool = True) -> np.ndarray:
        """Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            normalize: Whether to normalize embeddings
            
        Returns:
            Array of embedding vectors
        """
        response = self.client.post(
            "/api/embed/batch",
            json={"texts": texts, "normalize": normalize}
        )
        response.raise_for_status()
        return np.array(response.json()["embeddings"])
    
    def search(
        self,
        query: str,
        limit: int = 10,
        threshold: float = 0.5,
        source_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Semantic search
        
        Args:
            query: Search query
            limit: Max results
            threshold: Similarity threshold
            source_type: Filter by source type
            
        Returns:
            List of search results
        """
        params = {
            "q": query,
            "limit": limit,
            "threshold": threshold
        }
        if source_type:
            params["source_type"] = source_type
        
        response = self.client.get("/api/search", params=params)
        response.raise_for_status()
        return response.json()["results"]
    
    def similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity score (0-1)
        """
        response = self.client.post(
            "/api/similarity",
            json={"text1": text1, "text2": text2}
        )
        response.raise_for_status()
        return response.json()["similarity"]
    
    def store_knowledge(
        self,
        content: str,
        source_type: str = "manual",
        source_path: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Store new knowledge
        
        Args:
            content: Knowledge content
            source_type: Source type
            source_path: Source path
            metadata: Additional metadata
            
        Returns:
            Storage response
        """
        response = self.client.post(
            "/api/knowledge/store",
            json={
                "content": content,
                "source_type": source_type,
                "source_path": source_path,
                "metadata": metadata or {}
            }
        )
        response.raise_for_status()
        return response.json()
    
    def get_context(
        self,
        query: str,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Get relevant context for a query
        
        Args:
            query: Context query
            max_results: Max context items
            
        Returns:
            List of context items
        """
        response = self.client.get(
            "/api/knowledge/context",
            params={"query": query, "max_results": max_results}
        )
        response.raise_for_status()
        return response.json()["context"]
    
    def get_health(self) -> Dict[str, Any]:
        """Get system health
        
        Returns:
            Health status
        """
        response = self.client.get("/api/system/health")
        response.raise_for_status()
        return response.json()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics
        
        Returns:
            System stats
        """
        response = self.client.get("/api/system/stats")
        response.raise_for_status()
        return response.json()
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.client.close()

