"""
Models for the books app - AI Book Intelligence Platform
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()



class Book(models.Model):
    """
    Represents a book with metadata and AI-generated insights.
    """
    GENRE_CHOICES = [
        ('fiction', 'Fiction'),
        ('non-fiction', 'Non-Fiction'),
        ('mystery', 'Mystery'),
        ('science', 'Science'),
        ('biography', 'Biography'),
        ('fantasy', 'Fantasy'),
        ('romance', 'Romance'),
        ('thriller', 'Thriller'),
        ('history', 'History'),
        ('self-help', 'Self-Help'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=500, db_index=True)
    author = models.CharField(max_length=300, db_index=True)
    description = models.TextField(help_text="Full book description or synopsis")
    rating = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        default=0.0,
        help_text="Book rating from 0 to 5"
    )
    review_count = models.IntegerField(default=0)
    goodreads_url = models.URLField(blank=True, null=True)
    cover_image_url = models.URLField(blank=True, null=True)
    genre = models.CharField(
        max_length=50,
        choices=GENRE_CHOICES,
        default='other',
        db_index=True
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When AI insights were generated"
    )
    
    class Meta:
        ordering = ['-rating', '-created_at']
        indexes = [
            models.Index(fields=['-rating']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['author', 'title']),
        ]
    
    def __str__(self):
        return f"{self.title} by {self.author} ({self.rating}★)"


class BookChunk(models.Model):
    """
    Text chunks of book descriptions for RAG (Retrieval Augmented Generation).
    Each chunk is embedded for semantic search.
    """
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='chunks')
    
    # Chunk content
    text = models.TextField(help_text="Text chunk from book description")
    chunk_index = models.IntegerField(help_text="Index of this chunk in the book")
    
    # Embedding data (serialized JSON array of floats)
    embedding = models.JSONField(
        null=True,
        blank=True,
        help_text="Vector embedding (384-dim for sentence-transformers)"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['book', 'chunk_index']
        indexes = [
            models.Index(fields=['book', 'chunk_index']),
        ]
        unique_together = ['book', 'chunk_index']
    
    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.book.title}"


class AIInsight(models.Model):
    """
    AI-generated insights for a book (summary, genre classification, sentiment, etc.).
    """
    INSIGHT_TYPE_CHOICES = [
        ('summary', 'Summary'),
        ('genre', 'Genre Classification'),
        ('sentiment', 'Sentiment Analysis'),
        ('recommendation', 'Recommendation Reason'),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='insights')
    insight_type = models.CharField(
        max_length=50,
        choices=INSIGHT_TYPE_CHOICES,
        db_index=True
    )
    content = models.TextField(help_text="The AI-generated insight text")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['book', 'insight_type']
        indexes = [
            models.Index(fields=['book', 'insight_type']),
        ]
        unique_together = ['book', 'insight_type']
    
    def __str__(self):
        return f"{self.get_insight_type_display()} for {self.book.title}"


class Recommendation(models.Model):
    """
    Recommended similar books based on AI analysis.
    """
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='recommendations_from'
    )
    recommended_book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='recommendations_to'
    )
    reason = models.TextField(help_text="Why this book is recommended")
    similarity_score = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Similarity score (0-1)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-similarity_score']
        unique_together = ['book', 'recommended_book']
        indexes = [
            models.Index(fields=['book', '-similarity_score']),
        ]
    
    def __str__(self):
        return f"{self.book.title} → {self.recommended_book.title}"


class Query(models.Model):
    """
    User RAG queries and their responses (for audit trail and caching).
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='queries', null=True, blank=True)
    
    # Query
    question = models.TextField(help_text="User's question")
    question_embedding = models.JSONField(
        null=True,
        blank=True,
        help_text="Embedding of the question"
    )
    
    # Response
    answer = models.TextField(help_text="LLM-generated answer")
    
    # Sources (which book chunks were used)
    sources = models.JSONField(
        default=list,
        help_text="List of chunk IDs used in the answer"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    response_time_ms = models.IntegerField(
        default=0,
        help_text="Time taken to generate response in milliseconds"
    )
    from_cache = models.BooleanField(
        default=False,
        help_text="Whether answer was retrieved from cache"
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Query: {self.question[:50]}... at {self.created_at}"
