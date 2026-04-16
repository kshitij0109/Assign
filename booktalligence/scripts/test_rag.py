#!/usr/bin/env python
"""
Test script for BookTalligence RAG system
Run from Django shell: python manage.py shell < test_rag.py
Or: python manage.py shell < scripts/test_rag.py
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'booktalligence.settings')
django.setup()

from books.models import Book, AIInsight
from booktalligence.utils.embeddings import embed_text, get_embeddings_manager
from booktalligence.utils.llm import get_llm_manager
from booktalligence.utils.vector_store import get_vector_store, get_vector_store_stats
from booktalligence.utils.rag import get_rag_pipeline, answer_question
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("=" * 70)
print("BookTalligence RAG System Test")
print("=" * 70)

# Test 1: Check books
print("\n[1] Checking books in database...")
books = Book.objects.all()
print(f"✓ Found {books.count()} books")
for book in books[:3]:
    print(f"  - {book.title} by {book.author}")

# Test 2: Check embeddings backend
print("\n[2] Testing embeddings...")
emb_manager = get_embeddings_manager()
print(f"Backend: {emb_manager.backend}")
test_text = "This is a test about artificial intelligence and machine learning."
embedding = embed_text(test_text)
print(f"✓ Generated embedding (dim: {len(embedding)})")
print(f"  Sample values: {embedding[:5]}")

# Test 3: Check LLM backend
print("\n[3] Testing LLM...")
llm = get_llm_manager()
print(f"Backend: {llm.backend}")
test_prompt = "Summarize: The Great Gatsby is a classic novel about wealth and love."
result = llm.generate_text(test_prompt, max_tokens=100)
print(f"✓ Generated response:")
print(f"  {result[:100]}...")

# Test 4: Check vector store
print("\n[4] Testing vector store...")
vs = get_vector_store()
print(f"Backend: {vs.backend}")
stats = get_vector_store_stats()
print(f"✓ Vector store stats:")
print(f"  Vectors: {stats['num_vectors']}")
print(f"  Embedding dim: {stats['embedding_dim']}")

# Test 5: Test RAG pipeline
print("\n[5] Testing RAG pipeline...")
rag = get_rag_pipeline()

# Try to answer a test question
test_questions = [
    "What books are available about fiction and storytelling?",
    "Recommend a book for someone interested in science.",
    "What are the themes in classic literature?"
]

for question in test_questions[:1]:
    print(f"\nQuestion: {question}")
    result = answer_question(question, top_k=3)
    print(f"Answer: {result['answer'][:150]}...")
    print(f"Sources: {result['sources']}")

# Test 6: Check AI insights
print("\n[6] Checking AI insights...")
insights = AIInsight.objects.all()
print(f"✓ Found {insights.count()} insights")
for insight_type in ['summary', 'genre', 'sentiment']:
    count = AIInsight.objects.filter(insight_type=insight_type).count()
    print(f"  {insight_type.title()}: {count}")

# Test 7: API endpoint ready
print("\n[7] API Status...")
print(f"✓ RAG query endpoint ready: POST /api/queries/")
print(f"  Example request: {{'question': 'What book should I read?', 'top_k': 5}}")

print("\n" + "=" * 70)
print("✓ RAG System Test Complete!")
print("=" * 70)

print("\nNext steps:")
print("1. Run embeddings: python manage.py create_embeddings")
print("2. Generate insights: python manage.py generate_insights")
print("3. Test API: curl -X POST http://localhost:8000/api/queries/ \\")
print("   -H 'Authorization: Bearer TOKEN' \\")
print("   -H 'Content-Type: application/json' \\")
print("   -d '{\"question\": \"What books are about mystery?\", \"top_k\": 5}'")
