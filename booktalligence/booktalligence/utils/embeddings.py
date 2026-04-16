"""
Embeddings utilities - Text embedding with fallback support
Supports: sentence-transformers (local) -> OpenAI -> mock embeddings (dev mode)
"""
import json
import hashlib
import numpy as np
from pathlib import Path
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

# Try to import ML libraries
try:
    from sentence_transformers import SentenceTransformer
    HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    HAS_SENTENCE_TRANSFORMERS = False
    logger.warning("sentence-transformers not installed. Embeddings will use OpenAI or mock mode.")

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    logger.warning("openai not installed. Embeddings will use mock mode.")


class EmbeddingsManager:
    """Manage text embeddings with fallback strategies"""
    
    EMBEDDING_DIM = 384  # all-MiniLM-L6-v2 dimension
    CACHE_PATH = Path(settings.MEDIA_ROOT) / "embeddings_cache.json"
    MODEL_NAME = "all-MiniLM-L6-v2"
    
    def __init__(self):
        self.model = None
        self.cache = self._load_cache()
        self.backend = self._detect_backend()
        logger.info(f"Embeddings initialized with backend: {self.backend}")
    
    def _detect_backend(self):
        """Detect which embedding backend is available"""
        if HAS_SENTENCE_TRANSFORMERS:
            try:
                self.model = SentenceTransformer(self.MODEL_NAME)
                return "sentence-transformers"
            except Exception as e:
                logger.warning(f"Failed to load sentence-transformers model: {e}")
        
        if HAS_OPENAI:
            api_key = settings.OPENAI_API_KEY
            if api_key and api_key != "sk-your-key-here-optional":
                openai.api_key = api_key
                return "openai"
        
        logger.warning("No ML backend available. Using mock embeddings for development.")
        return "mock"
    
    def _load_cache(self):
        """Load embedding cache from disk"""
        try:
            if self.CACHE_PATH.exists():
                with open(self.CACHE_PATH, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load embeddings cache: {e}")
        return {}
    
    def _save_cache(self):
        """Save embedding cache to disk"""
        try:
            self.CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(self.CACHE_PATH, 'w') as f:
                json.dump(self.cache, f)
        except Exception as e:
            logger.error(f"Failed to save embeddings cache: {e}")
    
    def _get_cache_key(self, text):
        """Generate cache key for text"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def embed_text(self, text):
        """Get embedding for a single text"""
        if not text or len(text.strip()) < 10:
            return np.zeros(self.EMBEDDING_DIM).tolist()
        
        # Check cache
        cache_key = self._get_cache_key(text)
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Generate embedding
        embedding = None
        if self.backend == "sentence-transformers":
            embedding = self._embed_sentence_transformers(text)
        elif self.backend == "openai":
            embedding = self._embed_openai(text)
        else:
            embedding = self._embed_mock(text)
        
        # Cache it
        self.cache[cache_key] = embedding
        self._save_cache()
        
        return embedding
    
    def embed_batch(self, texts):
        """Get embeddings for multiple texts"""
        embeddings = []
        uncached_indices = []
        uncached_texts = []
        
        # Check which texts are in cache
        for i, text in enumerate(texts):
            cache_key = self._get_cache_key(text)
            if cache_key in self.cache:
                embeddings.append(self.cache[cache_key])
            else:
                uncached_indices.append(i)
                uncached_texts.append(text)
                embeddings.append(None)
        
        # Embed uncached texts
        if uncached_texts:
            if self.backend == "sentence-transformers":
                new_embeddings = self._embed_batch_sentence_transformers(uncached_texts)
            elif self.backend == "openai":
                new_embeddings = self._embed_batch_openai(uncached_texts)
            else:
                new_embeddings = [self._embed_mock(text) for text in uncached_texts]
            
            # Place them in results and cache
            for idx, emb in zip(uncached_indices, new_embeddings):
                embeddings[idx] = emb
                cache_key = self._get_cache_key(texts[idx])
                self.cache[cache_key] = emb
            
            self._save_cache()
        
        return embeddings
    
    def _embed_sentence_transformers(self, text):
        """Embed text using sentence-transformers"""
        try:
            if self.model is None:
                self.model = SentenceTransformer(self.MODEL_NAME)
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"sentence-transformers embedding failed: {e}. Falling back to OpenAI.")
            return self._embed_openai(text) if HAS_OPENAI else self._embed_mock(text)
    
    def _embed_batch_sentence_transformers(self, texts):
        """Embed batch using sentence-transformers"""
        try:
            if self.model is None:
                self.model = SentenceTransformer(self.MODEL_NAME)
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            return [e.tolist() for e in embeddings]
        except Exception as e:
            logger.error(f"Batch embedding failed: {e}. Falling back to individual embeddings.")
            return [self._embed_openai(text) if HAS_OPENAI else self._embed_mock(text) for text in texts]
    
    def _embed_openai(self, text):
        """Embed text using OpenAI API"""
        try:
            response = openai.Embedding.create(
                input=text[:8191],  # OpenAI text limit
                model="text-embedding-3-small"
            )
            return response['data'][0]['embedding']
        except Exception as e:
            logger.error(f"OpenAI embedding failed: {e}. Using mock embeddings.")
            return self._embed_mock(text)
    
    def _embed_batch_openai(self, texts):
        """Embed batch using OpenAI API"""
        try:
            texts_limited = [t[:8191] for t in texts]
            response = openai.Embedding.create(
                input=texts_limited,
                model="text-embedding-3-small"
            )
            return [item['embedding'] for item in sorted(response['data'], key=lambda x: x['index'])]
        except Exception as e:
            logger.error(f"Batch OpenAI embedding failed: {e}. Using mock embeddings.")
            return [self._embed_mock(text) for text in texts]
    
    def _embed_mock(self, text):
        """Generate deterministic mock embedding for testing (384-dim)"""
        # Use hash of text to create deterministic but varied embeddings
        hash_obj = hashlib.sha256(text.encode())
        hash_hex = hash_obj.hexdigest()
        
        # Create deterministic random embedding from hash
        np.random.seed(int(hash_hex[:16], 16) % (2**32))
        embedding = np.random.randn(self.EMBEDDING_DIM).astype(np.float32)
        
        # Normalize
        embedding = embedding / (np.linalg.norm(embedding) + 1e-8)
        
        return embedding.tolist()


# Singleton instance
_embeddings_manager = None

def get_embeddings_manager():
    """Get or create embeddings manager singleton"""
    global _embeddings_manager
    if _embeddings_manager is None:
        _embeddings_manager = EmbeddingsManager()
    return _embeddings_manager


def embed_text(text):
    """Convenience function to embed single text"""
    return get_embeddings_manager().embed_text(text)


def embed_batch(texts):
    """Convenience function to embed multiple texts"""
    return get_embeddings_manager().embed_batch(texts)
