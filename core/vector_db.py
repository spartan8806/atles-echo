"""FAISS vector database for fast similarity search"""
import faiss
import numpy as np
from typing import List, Tuple, Optional
from pathlib import Path
import json
from loguru import logger
import time
from threading import Lock


class VectorDB:
    """FAISS-based vector database"""
    
    def __init__(
        self,
        dimension: int = 768,
        index_type: str = "FlatIP",
        index_path: Optional[Path] = None,
        metadata_path: Optional[Path] = None
    ):
        """Initialize vector database
        
        Args:
            dimension: Embedding dimension
            index_type: FAISS index type (FlatIP, IVF, etc.)
            index_path: Path to save/load index
            metadata_path: Path to save/load metadata
        """
        self.dimension = dimension
        self.index_type = index_type
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.lock = Lock()
        
        # Initialize index
        if index_path and index_path.exists():
            self.load()
        else:
            self.index = self._create_index(index_type, dimension)
            self.id_map = {}  # Maps FAISS ID to knowledge ID
            self.next_id = 0
        
        logger.info(
            f"VectorDB initialized (type: {index_type}, "
            f"dimension: {dimension}, size: {self.index.ntotal})"
        )
    
    def _create_index(self, index_type: str, dimension: int) -> faiss.Index:
        """Create FAISS index
        
        Args:
            index_type: Index type
            dimension: Vector dimension
            
        Returns:
            FAISS index
        """
        if index_type == "FlatIP":
            # Flat index with inner product (cosine similarity)
            return faiss.IndexFlatIP(dimension)
        elif index_type == "FlatL2":
            # Flat index with L2 distance
            return faiss.IndexFlatL2(dimension)
        elif index_type == "IVF":
            # Inverted file index (for large datasets)
            quantizer = faiss.IndexFlatIP(dimension)
            nlist = 100  # Number of clusters
            return faiss.IndexIVFFlat(quantizer, dimension, nlist)
        else:
            raise ValueError(f"Unknown index type: {index_type}")
    
    def add(
        self,
        embeddings: np.ndarray,
        knowledge_ids: List[str]
    ) -> List[int]:
        """Add embeddings to index
        
        Args:
            embeddings: Array of embeddings (N x dimension)
            knowledge_ids: List of knowledge IDs
            
        Returns:
            List of FAISS IDs
        """
        with self.lock:
            # Ensure embeddings are float32
            if embeddings.dtype != np.float32:
                embeddings = embeddings.astype(np.float32)
            
            # Ensure 2D array
            if len(embeddings.shape) == 1:
                embeddings = embeddings.reshape(1, -1)
            
            # Add to index
            start = time.time()
            faiss_ids = list(range(self.next_id, self.next_id + len(embeddings)))
            self.index.add(embeddings)
            
            # Update ID mapping
            for faiss_id, knowledge_id in zip(faiss_ids, knowledge_ids):
                self.id_map[faiss_id] = knowledge_id
            
            self.next_id += len(embeddings)
            
            logger.debug(
                f"Added {len(embeddings)} embeddings in {time.time() - start:.3f}s "
                f"(total: {self.index.ntotal})"
            )
            
            return faiss_ids
    
    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 10,
        threshold: float = 0.0
    ) -> Tuple[List[str], List[float]]:
        """Search for similar embeddings
        
        Args:
            query_embedding: Query embedding (dimension,)
            k: Number of results
            threshold: Minimum similarity threshold
            
        Returns:
            Tuple of (knowledge_ids, similarities)
        """
        with self.lock:
            # Ensure query is float32 and 2D
            if query_embedding.dtype != np.float32:
                query_embedding = query_embedding.astype(np.float32)
            if len(query_embedding.shape) == 1:
                query_embedding = query_embedding.reshape(1, -1)
            
            # Search
            start = time.time()
            similarities, faiss_ids = self.index.search(query_embedding, k)
            
            # Convert to lists
            similarities = similarities[0].tolist()
            faiss_ids = faiss_ids[0].tolist()
            
            # Filter by threshold and map to knowledge IDs
            results = []
            scores = []
            for faiss_id, similarity in zip(faiss_ids, similarities):
                if similarity >= threshold and faiss_id in self.id_map:
                    results.append(self.id_map[faiss_id])
                    scores.append(float(similarity))
            
            logger.debug(
                f"Search completed in {time.time() - start:.3f}s "
                f"({len(results)} results above threshold {threshold})"
            )
            
            return results, scores
    
    def batch_search(
        self,
        query_embeddings: np.ndarray,
        k: int = 10,
        threshold: float = 0.0
    ) -> List[Tuple[List[str], List[float]]]:
        """Search for multiple queries
        
        Args:
            query_embeddings: Array of query embeddings (N x dimension)
            k: Number of results per query
            threshold: Minimum similarity threshold
            
        Returns:
            List of (knowledge_ids, similarities) tuples
        """
        results = []
        for query_embedding in query_embeddings:
            result = self.search(query_embedding, k=k, threshold=threshold)
            results.append(result)
        return results
    
    def delete(self, knowledge_id: str) -> bool:
        """Delete embedding by knowledge ID
        
        Note: FAISS doesn't support efficient deletion,
        so we just remove from ID mapping. Consider rebuilding
        index periodically to reclaim space.
        
        Args:
            knowledge_id: Knowledge ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        with self.lock:
            # Find FAISS ID
            faiss_id = None
            for fid, kid in self.id_map.items():
                if kid == knowledge_id:
                    faiss_id = fid
                    break
            
            if faiss_id is not None:
                del self.id_map[faiss_id]
                logger.debug(f"Deleted knowledge ID: {knowledge_id}")
                return True
            
            return False
    
    def save(self):
        """Save index and metadata to disk"""
        if not self.index_path or not self.metadata_path:
            logger.warning("No paths configured, skipping save")
            return
        
        with self.lock:
            # Create directories
            self.index_path.parent.mkdir(parents=True, exist_ok=True)
            self.metadata_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save FAISS index
            start = time.time()
            faiss.write_index(self.index, str(self.index_path))
            
            # Save metadata
            metadata = {
                "dimension": self.dimension,
                "index_type": self.index_type,
                "next_id": self.next_id,
                "id_map": self.id_map,
                "total_embeddings": self.index.ntotal
            }
            
            with open(self.metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(
                f"Saved index ({self.index.ntotal} embeddings) "
                f"in {time.time() - start:.3f}s"
            )
    
    def load(self):
        """Load index and metadata from disk"""
        if not self.index_path or not self.metadata_path:
            raise ValueError("No paths configured")
        
        if not self.index_path.exists() or not self.metadata_path.exists():
            raise FileNotFoundError("Index or metadata file not found")
        
        # Load FAISS index
        start = time.time()
        self.index = faiss.read_index(str(self.index_path))
        
        # Load metadata
        with open(self.metadata_path, 'r') as f:
            metadata = json.load(f)
        
        self.dimension = metadata["dimension"]
        self.index_type = metadata["index_type"]
        self.next_id = metadata["next_id"]
        # Convert string keys back to int
        self.id_map = {int(k): v for k, v in metadata["id_map"].items()}
        
        logger.info(
            f"Loaded index ({self.index.ntotal} embeddings) "
            f"in {time.time() - start:.3f}s"
        )
    
    def get_stats(self) -> dict:
        """Get database statistics
        
        Returns:
            Dict with stats
        """
        with self.lock:
            return {
                "total_embeddings": self.index.ntotal,
                "dimension": self.dimension,
                "index_type": self.index_type,
                "active_mappings": len(self.id_map)
            }

