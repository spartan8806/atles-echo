"""Embedding engine using ATLES Champion model"""
from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np
from loguru import logger
import torch
from pathlib import Path
import time


class EmbeddingEngine:
    """ATLES Champion embedding engine"""
    
    def __init__(
        self,
        model_name: str = "spartan8806/atles-champion-embedding",
        device: str = "cpu",
        batch_size: int = 32
    ):
        """Initialize embedding engine
        
        Args:
            model_name: HuggingFace model name
            device: 'cpu' or 'cuda'
            batch_size: Batch size for encoding
        """
        self.model_name = model_name
        self.device = device
        self.batch_size = batch_size
        
        logger.info(f"Loading embedding model: {model_name}")
        start = time.time()
        
        self.model = SentenceTransformer(model_name, device=device)
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        logger.info(
            f"Model loaded in {time.time() - start:.2f}s "
            f"(dimension: {self.dimension}, device: {device})"
        )
    
    def encode(
        self,
        texts: Union[str, List[str]],
        normalize: bool = True,
        show_progress: bool = False
    ) -> np.ndarray:
        """Generate embeddings for text(s)
        
        Args:
            texts: Single text or list of texts
            normalize: Whether to normalize embeddings
            show_progress: Show progress bar
            
        Returns:
            numpy array of embeddings (N x dimension)
        """
        if isinstance(texts, str):
            texts = [texts]
        
        start = time.time()
        
        embeddings = self.model.encode(
            texts,
            batch_size=self.batch_size,
            normalize_embeddings=normalize,
            show_progress_bar=show_progress,
            convert_to_numpy=True
        )
        
        duration = time.time() - start
        speed = len(texts) / duration if duration > 0 else 0
        
        logger.debug(
            f"Encoded {len(texts)} texts in {duration:.3f}s "
            f"({speed:.1f} texts/sec)"
        )
        
        return embeddings
    
    def encode_batch(
        self,
        texts: List[str],
        normalize: bool = True
    ) -> np.ndarray:
        """Encode batch of texts (alias for encode)"""
        return self.encode(texts, normalize=normalize)
    
    def similarity(
        self,
        text1: str,
        text2: str,
        normalize: bool = True
    ) -> float:
        """Calculate cosine similarity between two texts
        
        Args:
            text1: First text
            text2: Second text
            normalize: Whether to normalize embeddings
            
        Returns:
            Similarity score (0-1)
        """
        embeddings = self.encode([text1, text2], normalize=normalize)
        
        # Cosine similarity (dot product of normalized vectors)
        similarity = float(np.dot(embeddings[0], embeddings[1]))
        
        return similarity
    
    def batch_similarity(
        self,
        query: str,
        texts: List[str],
        normalize: bool = True
    ) -> np.ndarray:
        """Calculate similarity between query and multiple texts
        
        Args:
            query: Query text
            texts: List of texts to compare
            normalize: Whether to normalize embeddings
            
        Returns:
            Array of similarity scores
        """
        # Encode query
        query_embedding = self.encode(query, normalize=normalize)
        
        # Encode texts
        text_embeddings = self.encode(texts, normalize=normalize)
        
        # Calculate similarities
        similarities = np.dot(text_embeddings, query_embedding[0])
        
        return similarities
    
    def get_info(self) -> dict:
        """Get model information
        
        Returns:
            Dict with model info
        """
        return {
            "model_name": self.model_name,
            "dimension": self.dimension,
            "device": self.device,
            "batch_size": self.batch_size,
            "max_seq_length": self.model.max_seq_length
        }


# Global embedding engine instance
_engine = None


def get_engine(
    model_name: str = "spartan8806/atles-champion-embedding",
    device: str = "cpu",
    batch_size: int = 32
) -> EmbeddingEngine:
    """Get or create global embedding engine
    
    Args:
        model_name: HuggingFace model name
        device: 'cpu' or 'cuda'
        batch_size: Batch size for encoding
        
    Returns:
        EmbeddingEngine instance
    """
    global _engine
    
    if _engine is None:
        _engine = EmbeddingEngine(
            model_name=model_name,
            device=device,
            batch_size=batch_size
        )
    
    return _engine

