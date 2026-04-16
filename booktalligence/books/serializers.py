"""
Serializers for the books app - API data validation and transformation
"""
from rest_framework import serializers
from .models import Book, BookChunk, AIInsight, Recommendation, Query


class BookChunkSerializer(serializers.ModelSerializer):
    """Serializer for BookChunk model"""
    class Meta:
        model = BookChunk
        fields = ['id', 'text', 'chunk_index', 'created_at']
        read_only_fields = ['id', 'created_at']


class AIInsightSerializer(serializers.ModelSerializer):
    """Serializer for AIInsight model"""
    insight_type_display = serializers.CharField(
        source='get_insight_type_display',
        read_only=True
    )
    
    class Meta:
        model = AIInsight
        fields = ['id', 'insight_type', 'insight_type_display', 'content', 'created_at']
        read_only_fields = ['id', 'created_at']


class RecommendationSerializer(serializers.ModelSerializer):
    """Serializer for Recommendation model"""
    recommended_book_title = serializers.CharField(
        source='recommended_book.title',
        read_only=True
    )
    recommended_book_author = serializers.CharField(
        source='recommended_book.author',
        read_only=True
    )
    
    class Meta:
        model = Recommendation
        fields = [
            'id', 'recommended_book', 'recommended_book_title',
            'recommended_book_author', 'reason', 'similarity_score', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class BookDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Book model (with nested relationships)"""
    chunks = BookChunkSerializer(many=True, read_only=True)
    insights = AIInsightSerializer(many=True, read_only=True)
    recommendations_from = RecommendationSerializer(many=True, read_only=True, source='recommendations_from')
    genre_display = serializers.CharField(source='get_genre_display', read_only=True)
    
    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'description', 'rating', 'review_count',
            'goodreads_url', 'cover_image_url', 'genre', 'genre_display',
            'chunks', 'insights', 'recommendations_from',
            'created_at', 'updated_at', 'processed_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'processed_at']


class BookSerializer(serializers.ModelSerializer):
    """List serializer for Book model (lightweight)"""
    genre_display = serializers.CharField(source='get_genre_display', read_only=True)
    
    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'description', 'rating', 'review_count',
            'cover_image_url', 'genre', 'genre_display', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class QuerySerializer(serializers.ModelSerializer):
    """Serializer for Query (RAG Q&A)"""
    class Meta:
        model = Query
        fields = [
            'id', 'question', 'answer', 'sources',
            'created_at', 'response_time_ms', 'from_cache'
        ]
        read_only_fields = ['id', 'answer', 'sources', 'created_at', 'response_time_ms', 'from_cache']


class QueryCreateSerializer(serializers.Serializer):
    """Serializer for creating a new Query (RAG Q&A)"""
    question = serializers.CharField(max_length=1000)
    top_k = serializers.IntegerField(default=5, min_value=1, max_value=20)
    
    def validate_question(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("Question must be at least 3 characters long")
        return value
