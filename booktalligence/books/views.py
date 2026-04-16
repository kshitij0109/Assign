"""
Views for the books app - REST API endpoints
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.utils import timezone
import logging

from .models import Book, BookChunk, AIInsight, Recommendation, Query
from .serializers import (
    BookSerializer, BookDetailSerializer, RecommendationSerializer,
    QuerySerializer, QueryCreateSerializer
)

logger = logging.getLogger(__name__)


class StandardPagination(PageNumberPagination):
    """Standard pagination for list views"""
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class BookViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Book CRUD operations
    
    list: GET /api/books/ - List all books (paginated)
    retrieve: GET /api/books/{id}/ - Get single book with insights
    create: POST /api/books/ - Create new book
    destroy: DELETE /api/books/{id}/ - Delete book
    """
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    pagination_class = StandardPagination
    permission_classes = [permissions.IsAuthenticated]
    filter_fields = ['genre', 'author']
    search_fields = ['title', 'author', 'description']
    ordering_fields = ['rating', 'created_at']
    ordering = ['-rating', '-created_at']
    
    def get_serializer_class(self):
        """Use detailed serializer for retrieve, lightweight for list"""
        if self.action == 'retrieve':
            return BookDetailSerializer
        return BookSerializer
    
    @action(detail=True, methods=['get'])
    def recommendations(self, request, pk=None):
        """
        GET /api/books/{id}/recommendations/ - Get recommended books
        """
        book = self.get_object()
        recommendations = book.recommendations_from.all()
        serializer = RecommendationSerializer(recommendations, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def insights(self, request, pk=None):
        """
        GET /api/books/{id}/insights/ - Get AI insights for this book
        """
        book = self.get_object()
        insights = book.insights.all()
        from .serializers import AIInsightSerializer
        serializer = AIInsightSerializer(insights, many=True)
        return Response(serializer.data)


class RecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing recommendations (read-only)
    
    list: GET /api/recommendations/ - List all recommendations
    retrieve: GET /api/recommendations/{id}/ - Get single recommendation
    """
    queryset = Recommendation.objects.all()
    serializer_class = RecommendationSerializer
    pagination_class = StandardPagination
    permission_classes = [permissions.IsAuthenticated]
    ordering = ['-similarity_score']


class QueryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for RAG Q&A queries
    
    list: GET /api/queries/ - List user's queries
    create: POST /api/queries/ - Submit new RAG query
    retrieve: GET /api/queries/{id}/ - Get specific query + answer
    """
    serializer_class = QuerySerializer
    pagination_class = StandardPagination
    permission_classes = [permissions.IsAuthenticated]
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Users only see their own queries"""
        return Query.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        """Use QueryCreateSerializer for POST requests"""
        if self.action == 'create':
            return QueryCreateSerializer
        return QuerySerializer
    
    def create(self, request, *args, **kwargs):
        """
        POST /api/queries/ - Submit RAG query
        Request body: {"question": "...", "top_k": 5}
        Response: {"id": 1, "question": "...", "answer": "...", "sources": [...], ...}
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        question = serializer.validated_data['question']
        top_k = serializer.validated_data.get('top_k', 5)
        
        try:
            # Import here to avoid circular imports
            from booktalligence.utils.rag import answer_question
            import time
            
            start_time = time.time()
            
            # Generate answer using RAG pipeline
            result = answer_question(question, top_k=top_k)
            
            response_time_ms = int((time.time() - start_time) * 1000)
            
            # Save query to database
            query = Query.objects.create(
                user=request.user,
                question=question,
                answer=result.get('answer', ''),
                sources=result.get('sources', []),
                response_time_ms=response_time_ms,
                from_cache=result.get('from_cache', False)
            )
            
            output_serializer = QuerySerializer(query)
            return Response(output_serializer.data, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            logger.error(f"Error in RAG query: {str(e)}")
            return Response(
                {'error': f'Failed to generate answer: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
