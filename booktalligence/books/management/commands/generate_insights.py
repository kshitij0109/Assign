"""
Management command: Generate AI insights for all books
Usage: python manage.py generate_insights
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from books.models import Book, AIInsight
from booktalligence.utils.llm import get_llm_manager
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Generate AI insights (summary, genre, sentiment) for all books'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--rebuild',
            action='store_true',
            help='Rebuild all insights (delete existing)'
        )
        parser.add_argument(
            '--insights',
            default='summary,genre,sentiment',
            help='Comma-separated list of insight types to generate'
        )
    
    def handle(self, *args, **options):
        rebuild = options['rebuild']
        insight_types = [t.strip() for t in options['insights'].split(',')]
        
        if rebuild:
            AIInsight.objects.all().delete()
            self.stdout.write(self.style.WARNING('Deleted all existing insights'))
        
        books = Book.objects.all()
        total_books = books.count()
        
        if total_books == 0:
            self.stdout.write(self.style.WARNING('No books found in database'))
            return
        
        self.stdout.write(f'Generating insights for {total_books} books...')
        self.stdout.write(f'Insight types: {", ".join(insight_types)}')
        
        llm = get_llm_manager()
        total_insights = 0
        
        with transaction.atomic():
            for i, book in enumerate(books, 1):
                try:
                    book_text = f"{book.title}. {book.description}"
                    
                    for insight_type in insight_types:
                        insight_type = insight_type.lower()
                        
                        # Skip if exists
                        if AIInsight.objects.filter(book=book, insight_type=insight_type).exists():
                            continue
                        
                        # Generate insight
                        if insight_type == 'summary':
                            content = llm.summarize_text(book_text, max_summary_length=200)
                        elif insight_type == 'genre':
                            content = llm.classify_genre(book_text)
                        elif insight_type == 'sentiment':
                            content = llm.analyze_sentiment(book_text)
                        else:
                            continue
                        
                        # Save insight
                        AIInsight.objects.create(
                            book=book,
                            insight_type=insight_type,
                            content=content
                        )
                        
                        total_insights += 1
                    
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ [{i}/{total_books}] {book.title}')
                    )
                
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'✗ [{i}/{total_books}] {book.title}: {str(e)}'))
                    logger.exception(f'Failed to generate insights for book {book.id}')
        
        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Generated {total_insights} insights across {total_books} books')
        )
