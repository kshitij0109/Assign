"""
Django management command to seed the database with mock data
Usage: python manage.py seed_db
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from books.models import Book, BookChunk
import json
import os

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with mock book data'
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting database seeding...'))
        
        # Create admin user
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser(
                username='admin',
                email='admin@booktalligence.local',
                password='admin123'
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created admin user: admin'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists'))
        
        # Create mock books
        mock_books = [
            {
                'title': '1984',
                'author': 'George Orwell',
                'description': 'A dystopian novel set in a totalitarian state where individual freedom is suppressed. Winston Smith, the protagonist, works for the Ministry of Truth and begins to question the regime\'s control. This classic explores themes of power, surveillance, and the manipulation of truth.',
                'rating': 4.8,
                'review_count': 2150,
                'genre': 'fiction',
                'goodreads_url': 'https://www.goodreads.com/book/show/40961427-1984',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/7778262-M.jpg'
            },
            {
                'title': 'To Kill a Mockingbird',
                'author': 'Harper Lee',
                'description': 'Set in the Deep South during the 1930s, this novel follows young Scout Finch as she navigates the complexities of racial injustice and moral growth. Her father, lawyer Atticus Finch, defends a Black man falsely accused of crime, showcasing themes of courage, prejudice, and human dignity.',
                'rating': 4.9,
                'review_count': 1890,
                'genre': 'fiction',
                'goodreads_url': 'https://www.goodreads.com/book/show/2657.To_Kill_a_Mockingbird',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/8399347-M.jpg'
            },
            {
                'title': 'Atomic Habits',
                'author': 'James Clear',
                'description': 'An insightful self-help book that reveals how small habits compound to create remarkable results. Clear provides practical strategies for building good habits, breaking bad ones, and creating lasting behavior change. Perfect for anyone looking to improve their life through incremental progress.',
                'rating': 4.7,
                'review_count': 2890,
                'genre': 'self-help',
                'goodreads_url': 'https://www.goodreads.com/book/show/40121378-atomic-habits',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/10667562-M.jpg'
            },
            {
                'title': 'The Great Gatsby',
                'author': 'F. Scott Fitzgerald',
                'description': 'A masterpiece of American literature set in the Jazz Age. The story follows Jay Gatsby\'s obsessive quest to reunite with his lost love, Daisy Buchanan. Through Nick Carraway\'s narration, Fitzgerald critiques the American Dream and explores themes of wealth, desire, and the past\'s inescapable hold.',
                'rating': 4.6,
                'review_count': 1650,
                'genre': 'fiction',
                'goodreads_url': 'https://www.goodreads.com/book/show/4671.The_Great_Gatsby',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/8240033-M.jpg'
            },
            {
                'title': 'A Brief History of Time',
                'author': 'Stephen Hawking',
                'description': 'A groundbreaking science book that makes complex concepts of physics accessible to general audiences. Hawking explores black holes, the nature of time, the Big Bang, and the fundamental forces of the universe, challenging our understanding of reality.',
                'rating': 4.4,
                'review_count': 1200,
                'genre': 'science',
                'goodreads_url': 'https://www.goodreads.com/book/show/3869.A_Brief_History_of_Time',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/8283139-M.jpg'
            },
            {
                'title': 'The Hobbit',
                'author': 'J.R.R. Tolkien',
                'description': 'A fantasy adventure following Bilbo Baggins, a reluctant hobbit who embarks on an unexpected journey with a group of dwarves. As they quest for treasure guarded by the dragon Smaug, Bilbo discovers courage, friendship, and his own heroic potential.',
                'rating': 4.8,
                'review_count': 1560,
                'genre': 'fantasy',
                'goodreads_url': 'https://www.goodreads.com/book/show/3.The_Hobbit',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/8410024-M.jpg'
            },
            {
                'title': 'The Catcher in the Rye',
                'author': 'J.D. Salinger',
                'description': 'Following the teenage protagonist Holden Caulfield through New York City, this novel captures his angst, alienation, and coming-of-age struggles. Salinger\'s controversial work explores themes of innocence, rebellion, and the loss of childhood.',
                'rating': 4.3,
                'review_count': 980,
                'genre': 'fiction',
                'goodreads_url': 'https://www.goodreads.com/book/show/4177.The_Catcher_in_the_Rye',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/8235695-M.jpg'
            },
            {
                'title': 'Sapiens',
                'author': 'Yuval Noah Harari',
                'description': 'An ambitious exploration of human history from the emergence of Homo sapiens to the modern era. Harari examines the cognitive, agricultural, and scientific revolutions that shaped our species, offering profound insights into how we became who we are.',
                'rating': 4.5,
                'review_count': 1420,
                'genre': 'non-fiction',
                'goodreads_url': 'https://www.goodreads.com/book/show/23692271-sapiens',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/10533277-M.jpg'
            },
            {
                'title': 'The Girl with the Dragon Tattoo',
                'author': 'Stieg Larsson',
                'description': 'A gripping mystery thriller featuring journalist Mikael Blomkvist and the enigmatic hacker Lisbeth Salander. Together, they investigate a decades-old disappearance, uncovering dark secrets and corporate corruption in a tense page-turner.',
                'rating': 4.6,
                'review_count': 1340,
                'genre': 'mystery',
                'goodreads_url': 'https://www.goodreads.com/book/show/2429135-the-girl-with-the-dragon-tattoo',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/8334537-M.jpg'
            },
            {
                'title': 'The Art of War',
                'author': 'Sun Tzu',
                'description': 'An ancient Chinese military treatise that remains one of the most influential strategic texts ever written. Sun Tzu\'s principles on conflict, tactics, and strategy have been applied far beyond warfare to business, politics, and personal development.',
                'rating': 4.5,
                'review_count': 850,
                'genre': 'non-fiction',
                'goodreads_url': 'https://www.goodreads.com/book/show/10534.The_Art_of_War',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/8409866-M.jpg'
            },
            {
                'title': 'Pride and Prejudice',
                'author': 'Jane Austen',
                'description': 'A classic romance novel set in Regency England. Elizabeth Bennet navigates societal expectations, family pressures, and her own prejudices as she develops feelings for the seemingly arrogant Mr. Darcy. Austen\'s witty social commentary remains timeless.',
                'rating': 4.7,
                'review_count': 1100,
                'genre': 'romance',
                'goodreads_url': 'https://www.goodreads.com/book/show/1885.Pride_and_Prejudice',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/8397316-M.jpg'
            },
            {
                'title': 'The Silent Patient',
                'author': 'Alex Michaelides',
                'description': 'A psychological thriller about a woman who shoots her husband five times and then never speaks again. Psychotherapist Theo Faber becomes obsessed with uncovering her motive in this twist-filled page-turner with a shocking ending.',
                'rating': 4.4,
                'review_count': 1620,
                'genre': 'thriller',
                'goodreads_url': 'https://www.goodreads.com/book/show/40097951-the-silent-patient',
                'cover_image_url': 'https://covers.openlibrary.org/b/id/10564068-M.jpg'
            }
        ]
        
        created_count = 0
        for book_data in mock_books:
            if not Book.objects.filter(title=book_data['title'], author=book_data['author']).exists():
                book = Book.objects.create(**book_data)
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Created book: {book.title}'))
            else:
                self.stdout.write(self.style.WARNING(f'Book already exists: {book_data["title"]}'))
        
        self.stdout.write(self.style.SUCCESS(
            f'\n✓ Database seeding complete! Created {created_count} new books.'
        ))
        self.stdout.write(self.style.WARNING(
            '\nNext steps:\n'
            '1. Create embeddings: python manage.py create_embeddings\n'
            '2. Generate AI insights: python manage.py generate_insights\n'
            '3. Start server: python manage.py runserver\n'
        ))
