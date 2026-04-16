"""
Management command: Full book processing (embeddings + insights + vector index)
Usage: python manage.py process_books_full
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from django.core.management import call_command
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Full book processing: create embeddings, generate insights, index in vector store'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--skip-embeddings',
            action='store_true',
            help='Skip embedding creation'
        )
        parser.add_argument(
            '--skip-insights',
            action='store_true',
            help='Skip insight generation'
        )
        parser.add_argument(
            '--rebuild',
            action='store_true',
            help='Rebuild all (delete existing embeddings/insights)'
        )
    
    def handle(self, *args, **options):
        skip_embeddings = options['skip_embeddings']
        skip_insights = options['skip_insights']
        rebuild = options['rebuild']
        
        self.stdout.write(self.style.SUCCESS('=' * 70))
        self.stdout.write(self.style.SUCCESS('BookTalligence Full Processing Pipeline'))
        self.stdout.write(self.style.SUCCESS('=' * 70))
        
        # Step 1: Create embeddings
        if not skip_embeddings:
            self.stdout.write('\n[1/2] Creating embeddings...')
            try:
                call_command('create_embeddings', rebuild=rebuild, batch_size=32)
                self.stdout.write(self.style.SUCCESS('✓ Embeddings created'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Failed to create embeddings: {e}'))
                logger.exception('Embeddings creation failed')
        
        # Step 2: Generate insights
        if not skip_insights:
            self.stdout.write('\n[2/2] Generating AI insights...')
            try:
                call_command(
                    'generate_insights',
                    rebuild=rebuild,
                    insights='summary,genre,sentiment'
                )
                self.stdout.write(self.style.SUCCESS('✓ Insights generated'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Failed to generate insights: {e}'))
                logger.exception('Insights generation failed')
        
        # Summary
        self.stdout.write('\n' + self.style.SUCCESS('=' * 70))
        self.stdout.write(self.style.SUCCESS('✓ Full processing complete!'))
        self.stdout.write(self.style.SUCCESS('=' * 70))
        
        # Status
        from books.models import Book, BookChunk, AIInsight
        from booktalligence.utils.vector_store import get_vector_store_stats
        
        num_books = Book.objects.count()
        num_chunks = BookChunk.objects.count()
        num_insights = AIInsight.objects.count()
        
        try:
            stats = get_vector_store_stats()
            vector_info = f"Vectors: {stats['num_vectors']}"
        except:
            vector_info = "Vectors: (unavailable)"
        
        self.stdout.write(f'Books: {num_books}')
        self.stdout.write(f'Chunks: {num_chunks}')
        self.stdout.write(f'Insights: {num_insights}')
        self.stdout.write(vector_info)
        
        self.stdout.write('\nNext steps:')
        self.stdout.write('1. Test RAG endpoint: POST /api/queries/')
        self.stdout.write('2. View insights: GET /api/books/{id}/insights/')
        self.stdout.write('3. Check admin: http://localhost:8000/admin/')
