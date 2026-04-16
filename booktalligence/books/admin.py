from django.contrib import admin

from .models import Book, BookChunk, AIInsight, Recommendation, Query


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """Admin interface for Book model"""
    list_display = ['title', 'author', 'rating', 'genre', 'created_at']
    list_filter = ['genre', 'rating', 'created_at']
    search_fields = ['title', 'author']
    readonly_fields = ['created_at', 'updated_at', 'processed_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'author', 'description', 'genre')
        }),
        ('Ratings & Reviews', {
            'fields': ('rating', 'review_count')
        }),
        ('URLs', {
            'fields': ('goodreads_url', 'cover_image_url'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'processed_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(BookChunk)
class BookChunkAdmin(admin.ModelAdmin):
    """Admin interface for BookChunk model"""
    list_display = ['book', 'chunk_index', 'created_at']
    list_filter = ['book', 'created_at']
    search_fields = ['book__title', 'text']
    readonly_fields = ['created_at']


@admin.register(AIInsight)
class AIInsightAdmin(admin.ModelAdmin):
    """Admin interface for AIInsight model"""
    list_display = ['book', 'insight_type', 'created_at']
    list_filter = ['insight_type', 'created_at']
    search_fields = ['book__title', 'content']
    readonly_fields = ['created_at']


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    """Admin interface for Recommendation model"""
    list_display = ['book', 'recommended_book', 'similarity_score', 'created_at']
    list_filter = ['similarity_score', 'created_at']
    search_fields = ['book__title', 'recommended_book__title', 'reason']
    readonly_fields = ['created_at']


@admin.register(Query)
class QueryAdmin(admin.ModelAdmin):
    """Admin interface for Query model"""
    list_display = ['question', 'user', 'response_time_ms', 'from_cache', 'created_at']
    list_filter = ['from_cache', 'created_at']
    search_fields = ['question', 'answer', 'user__username']
    readonly_fields = ['created_at', 'response_time_ms']
