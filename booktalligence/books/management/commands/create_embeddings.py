"""
Management command: Create embeddings for all books
Usage: python manage.py create_embeddings
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from books.models import Book, BookChunk
from booktalligence.utils.embeddings import embed_batch
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Create embeddings for all book descriptions and chunks'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--batch-size',
            type=int,
            default=32,
            help='Batch size for embedding generation'
        )
        parser.add_argument(
            '--rebuild',
            action='store_true',
            help='Rebuild all embeddings (delete existing)'
        )
    
    def handle(self, *args, **options):
        batch_size = options['batch_size']
        rebuild = options['rebuild']
        
        if rebuild:
            BookChunk.objects.all().delete()
            self.stdout.write(self.style.WARNING('Deleted all existing chunks'))
        
        books = Book.objects.all()
        total_books = books.count()
        
        if total_books == 0:
            self.stdout.write(self.style.WARNING('No books found in database'))
            return
        
        self.stdout.write(f'Creating embeddings for {total_books} books...')
        
        total_chunks = 0
        
        with transaction.atomic():
            for i, book in enumerate(books, 1):
                try:
                    # Get or create chunks from description
                    if not book.description:
                        self.stdout.write(self.style.WARNING(f'  Book {book.id} ({book.title}) has no description'))
                        continue
                    
                    # Create a text combining title and description
                    text = f"{book.title}. {book.description}"
                    
                    # Simple chunking: split by sentences
                    chunks = self._chunk_text(text)
                    
                    if not chunks:
                        continue
                    
                    # Get embeddings
                    embeddings = embed_batch(chunks)
                    
                    # Save chunks
                    for chunk_idx, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
                        BookChunk.objects.update_or_create(
                            book=book,
                            chunk_index=chunk_idx,
                            defaults={
                                'text': chunk_text,
                                'embedding': embedding
                            }
                        )
                    
                    total_chunks += len(chunks)
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ [{i}/{total_books}] {book.title}: {len(chunks)} chunks')
                    )
                
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'✗ [{i}/{total_books}] {book.title}: {str(e)}'))
                    logger.exception(f'Failed to create embeddings for book {book.id}')
        
        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Created embeddings for {total_books} books ({total_chunks} chunks total)')
        )
    
    def _chunk_text(self, text, max_chunk_size=500):
        """Simple chunking by splitting on sentence boundaries"""
        import re
        
        # Split on sentence boundaries
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            sentence_size = len(sentence)
            
            if current_size + sentence_size > max_chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [sentence]
                current_size = sentence_size
            else:
                current_chunk.append(sentence)
                current_size += sentence_size
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return [c.strip() for c in chunks if c.strip()]
