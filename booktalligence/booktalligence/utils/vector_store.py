"""
Vector store utilities - FAISS index management for semantic search
Supports: FAISS (local vector database) with disk persistence
"""
import json
import numpy as np
from pathlib import Path
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

# Try to import FAISS
try:
    import faiss
    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False
    logger.warning("faiss-cpu not installed. Vector store will use mock mode for development.")


class VectorStore:
    """Manage FAISS vector index with fallback to mock storage"""
    
    INDEX_PATH = Path(settings.MEDIA_ROOT) / "vector_store.faiss"
    METADATA_PATH = Path(settings.MEDIA_ROOT) / "vector_store_metadata.json"
    EMBEDDING_DIM = 384
    
    def __init__(self):
        self.index = None
        self.metadata = self._load_metadata()
        self.backend = self._detect_backend()
        self._load_index()
        logger.info(f"Vector store initialized with backend: {self.backend}")
    
    def _detect_backend(self):
        """Detect which vector store backend is available"""
        if HAS_FAISS:
            return "faiss"
        logger.warning("FAISS not available. Using in-memory mock vector store for development.")
        return "mock"
    
    def _load_metadata(self):
        """Load metadata mapping from disk"""
        try:
            if self.METADATA_PATH.exists():
                with open(self.METADATA_PATH, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load metadata: {e}")
        return {"vectors": {}}  # Format: {vector_id: {book_id, chunk_id, text, source}}
    
    def _save_metadata(self):
        """Save metadata to disk"""
        try:
            self.METADATA_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(self.METADATA_PATH, 'w') as f:
                json.dump(self.metadata, f)
        except Exception as e:
            logger.error(f"Failed to save metadata: {e}")
    
    def _load_index(self):
        """Load FAISS index from disk or create new"""
        if self.backend == "faiss":
            try:
                if self.INDEX_PATH.exists():
                    self.index = faiss.read_index(str(self.INDEX_PATH))
                    logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors")
                else:
                    self.index = faiss.IndexFlatL2(self.EMBEDDING_DIM)
                    logger.info("Created new FAISS index")
            except Exception as e:
                logger.error(f"Failed to load FAISS index: {e}")
                self.index = faiss.IndexFlatL2(self.EMBEDDING_DIM)
    
    def _save_index(self):
        """Save FAISS index to disk"""
        if self.backend == "faiss" and self.index is not None:
            try:
                self.INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
                faiss.write_index(self.index, str(self.INDEX_PATH))
                logger.debug("Saved FAISS index")
            except Exception as e:
                logger.error(f"Failed to save FAISS index: {e}")
    
    def add_vectors(self, embeddings, metadata_list):
        """
        Add embeddings to the index
        
        Args:
            embeddings: List of embedding vectors (384-dim)
            metadata_list: List of metadata dicts with keys: book_id, chunk_id, text, source
        
        Returns:
            List of vector IDs
        """
        if not embeddings:
            return []
        
        # Convert to numpy array
        if isinstance(embeddings[0], list):
            embeddings = np.array(embeddings, dtype=np.float32)
        
        vector_ids = []
        
        if self.backend == "faiss":
            try:
                # Add to FAISS index
                start_id = self.index.ntotal
                self.index.add(embeddings)
                
                # Store metadata
                for i, meta in enumerate(metadata_list):
                    vector_id = start_id + i
                    vector_ids.append(vector_id)
                    self.metadata["vectors"][str(vector_id)] = {
                        "book_id": meta.get("book_id"),
                        "chunk_id": meta.get("chunk_id"),
                        "text": meta.get("text", "")[:500],  # Store first 500 chars
                        "source": meta.get("source", "unknown")
                    }
                
                self._save_metadata()
                self._save_index()
                logger.info(f"Added {len(embeddings)} vectors to index")
            except Exception as e:
                logger.error(f"Failed to add vectors to FAISS: {e}")
        else:
            # Mock mode: just store in metadata
            start_id = len(self.metadata["vectors"])
            for i, meta in enumerate(metadata_list):
                vector_id = start_id + i
                vector_ids.append(vector_id)
                self.metadata["vectors"][str(vector_id)] = meta
            self._save_metadata()
        
        return vector_ids
    
    def search(self, embedding, k=5):
        """
        Search for similar vectors
        
        Args:
            embedding: Query embedding vector (384-dim)
            k: Number of results to return
        
        Returns:
            List of tuples: (distance, metadata)
        """
        if isinstance(embedding, list):
            embedding = np.array([embedding], dtype=np.float32)
        elif len(embedding.shape) == 1:
            embedding = embedding.reshape(1, -1)
        
        results = []
        
        if self.backend == "faiss":
            try:
                if self.index.ntotal == 0:
                    return []
                
                distances, indices = self.index.search(embedding, min(k, self.index.ntotal))
                
                for dist, idx in zip(distances[0], indices[0]):
                    if idx < 0:  # Invalid index
                        continue
                    
                    meta = self.metadata["vectors"].get(str(idx), {})
                    results.append({
                        "distance": float(dist),
                        "vector_id": int(idx),
                        "book_id": meta.get("book_id"),
                        "chunk_id": meta.get("chunk_id"),
                        "text": meta.get("text", ""),
                        "source": meta.get("source", "unknown")
                    })
            except Exception as e:
                logger.error(f"FAISS search failed: {e}")
        else:
            # Mock search: return random results
            import random
            all_vectors = list(self.metadata["vectors"].items())
            if not all_vectors:
                return []
            
            sample_size = min(k, len(all_vectors))
            sample = random.sample(all_vectors, sample_size)
            
            results = [
                {
                    "distance": random.uniform(0, 1),
                    "vector_id": int(vid),
                    "book_id": meta.get("book_id"),
                    "chunk_id": meta.get("chunk_id"),
                    "text": meta.get("text", ""),
                    "source": meta.get("source", "unknown")
                }
                for vid, meta in sample
            ]
        
        return results
    
    def clear(self):
        """Clear all vectors from index"""
        if self.backend == "faiss":
            self.index.reset()
        self.metadata = {"vectors": {}}
        self._save_metadata()
        if self.backend == "faiss":
            self._save_index()
        logger.info("Vector store cleared")
    
    def get_stats(self):
        """Get statistics about the index"""
        num_vectors = len(self.metadata["vectors"])
        
        if self.backend == "faiss":
            num_vectors = self.index.ntotal if self.index else 0
        
        return {
            "backend": self.backend,
            "num_vectors": num_vectors,
            "embedding_dim": self.EMBEDDING_DIM,
            "index_size_mb": self.INDEX_PATH.stat().st_size / (1024*1024) if self.INDEX_PATH.exists() else 0
        }


# Singleton instance
_vector_store = None

def get_vector_store():
    """Get or create vector store singleton"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store


def add_vectors(embeddings, metadata_list):
    """Convenience function to add vectors"""
    return get_vector_store().add_vectors(embeddings, metadata_list)


def search_vectors(embedding, k=5):
    """Convenience function to search vectors"""
    return get_vector_store().search(embedding, k)


def clear_vector_store():
    """Convenience function to clear index"""
    return get_vector_store().clear()


def get_vector_store_stats():
    """Convenience function to get stats"""
    return get_vector_store().get_stats()
