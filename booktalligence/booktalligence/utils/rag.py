"""
RAG (Retrieval Augmented Generation) pipeline - Context-aware question answering
Combines vector search with LLM generation
"""
import re
from django.conf import settings
from .embeddings import embed_text, embed_batch
from .vector_store import get_vector_store, add_vectors
from .llm import get_llm_manager
import logging

logger = logging.getLogger(__name__)


class RAGPipeline:
    """Retrieval Augmented Generation for book-based Q&A"""
    
    CHUNK_SIZE = 500  # Characters per chunk
    CHUNK_OVERLAP = 100  # Overlap between chunks
    
    def __init__(self):
        self.vector_store = get_vector_store()
        self.llm = get_llm_manager()
        self.embeddings_manager = None  # Lazy load
    
    def chunk_text(self, text, chunk_size=None, overlap=None):
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk in characters
            overlap: Number of overlapping characters between chunks
        
        Returns:
            List of text chunks
        """
        chunk_size = chunk_size or self.CHUNK_SIZE
        overlap = overlap or self.CHUNK_OVERLAP
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk = text[start:end]
            
            if chunk.strip():
                chunks.append(chunk)
            
            start = end - overlap
            
            if start >= len(text):
                break
        
        return chunks or [text]  # Return full text if no chunks possible
    
    def index_book(self, book):
        """
        Index a book's text for semantic search
        
        Args:
            book: Book object with text content to index
        """
        from books.models import Book, BookChunk
        
        if not hasattr(book, 'description') or not book.description:
            logger.warning(f"Book {book.id} has no description to index")
            return []
        
        try:
            # Chunk the text
            text = f"{book.title}. {book.description}"
            chunks = self.chunk_text(text)
            
            # Get embeddings for chunks
            embeddings = embed_batch(chunks)
            
            # Add to vector store with metadata
            metadata_list = [
                {
                    "book_id": book.id,
                    "chunk_id": i,
                    "text": chunk,
                    "source": f"{book.title} (chunk {i})"
                }
                for i, chunk in enumerate(chunks)
            ]
            
            vector_ids = self.vector_store.add_vectors(embeddings, metadata_list)
            
            # Save chunk records to database
            for i, chunk_text in enumerate(chunks):
                BookChunk.objects.update_or_create(
                    book=book,
                    chunk_index=i,
                    defaults={
                        "text": chunk_text,
                        "embedding": embeddings[i]
                    }
                )
            
            logger.info(f"Indexed book {book.id} with {len(chunks)} chunks")
            return vector_ids
        
        except Exception as e:
            logger.error(f"Failed to index book {book.id}: {e}")
            return []
    
    def build_context(self, query, top_k=3):
        """
        Find relevant book chunks for a query
        
        Args:
            query: User question
            top_k: Number of results to return
        
        Returns:
            List of relevant book chunks with metadata
        """
        try:
            # Get query embedding
            query_embedding = embed_text(query)
            
            # Search vector store
            results = self.vector_store.search(query_embedding, k=top_k)
            
            logger.info(f"Found {len(results)} context chunks for query")
            return results
        
        except Exception as e:
            logger.error(f"Failed to build context: {e}")
            return []
    
    def generate_answer(self, question, context_chunks, books_data=None):
        """
        Generate answer to a question using retrieved context
        
        Args:
            question: User's question
            context_chunks: Retrieved book chunks from vector store
            books_data: Optional full book data for rich context
        
        Returns:
            Generated answer with source attribution
        """
        try:
            # Format context
            context_text = "\n\n".join([
                f"From '{chunk['source']}':\n{chunk['text']}"
                for chunk in context_chunks[:3]
            ])
            
            if not context_text.strip():
                context_text = "No specific book content found for this query."
            
            # Create prompt
            prompt = f"""You are a knowledgeable book assistant. Answer the following question based on the provided book excerpts. 
If you cannot answer from the provided context, say so and suggest reading the full books mentioned.

Question: {question}

Book Context:
{context_text}

Answer:"""
            
            # Generate answer
            answer = self.llm.generate_text(prompt, max_tokens=500, temperature=0.7)
            
            # Extract source books
            sources = []
            seen_sources = set()
            for chunk in context_chunks[:3]:
                source = chunk.get("source", "Unknown")
                if source not in seen_sources:
                    sources.append(source)
                    seen_sources.add(source)
            
            logger.info(f"Generated answer for question: {question[:50]}...")
            
            return {
                "answer": answer,
                "sources": sources,
                "context_chunks": len(context_chunks),
                "model": "RAG Pipeline"
            }
        
        except Exception as e:
            logger.error(f"Failed to generate answer: {e}")
            return {
                "answer": f"Sorry, I encountered an error processing your question: {str(e)}",
                "sources": [],
                "context_chunks": 0,
                "model": "RAG Pipeline"
            }
    
    def answer_question(self, question, top_k=3):
        """
        End-to-end RAG: retrieve context and generate answer
        
        Args:
            question: User's question
            top_k: Number of context chunks to retrieve
        
        Returns:
            Complete answer with sources
        """
        try:
            # Retrieve context
            context = self.build_context(question, top_k=top_k)
            
            # Generate answer
            result = self.generate_answer(question, context)
            
            return result
        
        except Exception as e:
            logger.error(f"RAG pipeline failed: {e}")
            return {
                "answer": "I encountered an error while processing your question. Please try again.",
                "sources": [],
                "context_chunks": 0,
                "model": "RAG Pipeline"
            }
    
    def get_book_summary(self, book):
        """Generate a summary for a book using RAG context"""
        try:
            if not book.description:
                return None
            
            prompt = f"""Provide a concise 2-3 sentence summary of this book based on its description:

Title: {book.title}
Author: {book.author}
Description: {book.description}

Summary:"""
            
            summary = self.llm.generate_text(prompt, max_tokens=200)
            return summary
        
        except Exception as e:
            logger.error(f"Failed to generate summary: {e}")
            return None
    
    def get_vector_store_stats(self):
        """Get statistics about the RAG system"""
        return {
            "vector_store": self.vector_store.get_stats(),
            "llm_backend": self.llm.backend,
            "chunk_config": {
                "size": self.CHUNK_SIZE,
                "overlap": self.CHUNK_OVERLAP
            }
        }


# Singleton instance
_rag_pipeline = None

def get_rag_pipeline():
    """Get or create RAG pipeline singleton"""
    global _rag_pipeline
    if _rag_pipeline is None:
        _rag_pipeline = RAGPipeline()
    return _rag_pipeline


def answer_question(question, top_k=3):
    """Convenience function to answer questions"""
    return get_rag_pipeline().answer_question(question, top_k)


def index_book(book):
    """Convenience function to index a book"""
    return get_rag_pipeline().index_book(book)


def get_rag_stats():
    """Convenience function to get RAG stats"""
    return get_rag_pipeline().get_vector_store_stats()
