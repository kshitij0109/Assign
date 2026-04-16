"""
LLM utilities - Large Language Model integration with fallback support
Supports: LM Studio (local) -> OpenAI -> mock responses (dev mode)
"""
import requests
import json
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

# Try to import OpenAI
try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    logger.warning("openai not installed. LLM will use LM Studio or mock mode.")


class LLMManager:
    """Manage LLM inference with fallback strategies"""
    
    def __init__(self):
        self.lm_studio_url = settings.LM_STUDIO_BASE_URL
        self.openai_api_key = settings.OPENAI_API_KEY
        self.backend = self._detect_backend()
        logger.info(f"LLM initialized with backend: {self.backend}")
    
    def _detect_backend(self):
        """Detect which LLM backend is available"""
        # Try LM Studio
        try:
            response = requests.get(f"{self.lm_studio_url}/v1/models", timeout=2)
            if response.status_code == 200:
                return "lm-studio"
        except Exception as e:
            logger.debug(f"LM Studio not available: {e}")
        
        # Try OpenAI
        if HAS_OPENAI and self.openai_api_key and self.openai_api_key != "sk-your-key-here-optional":
            try:
                openai.api_key = self.openai_api_key
                return "openai"
            except Exception as e:
                logger.debug(f"OpenAI not available: {e}")
        
        logger.warning("No LLM backend available. Using mock responses for development.")
        return "mock"
    
    def generate_text(self, prompt, max_tokens=500, temperature=0.7):
        """Generate text using available LLM backend"""
        if self.backend == "lm-studio":
            return self._generate_lm_studio(prompt, max_tokens, temperature)
        elif self.backend == "openai":
            return self._generate_openai(prompt, max_tokens, temperature)
        else:
            return self._generate_mock(prompt)
    
    def _generate_lm_studio(self, prompt, max_tokens=500, temperature=0.7):
        """Generate text using LM Studio (local Mistral 7B)"""
        try:
            response = requests.post(
                f"{self.lm_studio_url}/v1/completions",
                json={
                    "prompt": prompt,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "top_p": 0.95,
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                text = data.get("choices", [{}])[0].get("text", "").strip()
                logger.info(f"LM Studio generated {len(text)} chars")
                return text
            else:
                logger.error(f"LM Studio error: {response.status_code}")
                return self._generate_openai(prompt, max_tokens, temperature) if HAS_OPENAI else self._generate_mock(prompt)
        
        except Exception as e:
            logger.error(f"LM Studio generation failed: {e}. Falling back to OpenAI or mock.")
            return self._generate_openai(prompt, max_tokens, temperature) if HAS_OPENAI else self._generate_mock(prompt)
    
    def _generate_openai(self, prompt, max_tokens=500, temperature=0.7):
        """Generate text using OpenAI API"""
        try:
            response = openai.Completion.create(
                engine="text-davinci-003",
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=0.95
            )
            text = response.choices[0].text.strip()
            logger.info(f"OpenAI generated {len(text)} chars")
            return text
        except Exception as e:
            logger.error(f"OpenAI generation failed: {e}. Using mock response.")
            return self._generate_mock(prompt)
    
    def _generate_mock(self, prompt):
        """Generate mock response for development"""
        mock_responses = {
            "summary": "This is a compelling story that explores themes of human nature, society, and personal growth. The narrative follows complex characters through their journey of self-discovery, touching on universal emotions and timeless questions. A must-read that resonates across generations.",
            "genre": "Fiction",
            "sentiment": "The book carries a thoughtful and introspective tone, blending moments of hope with darker undertones. Overall sentiment is positive with philosophical undertones.",
            "recommendation": "Readers who enjoy thought-provoking narratives and character-driven stories will appreciate this work.",
        }
        
        # Determine response type from prompt keywords
        for key, response in mock_responses.items():
            if key.lower() in prompt.lower():
                return response
        
        return "This is a well-crafted literary work that offers valuable insights and entertainment."
    
    def summarize_text(self, text, max_summary_length=200):
        """Generate a summary of text"""
        prompt = f"""Provide a concise summary of the following text in {max_summary_length} words or less. Focus on key themes and main points.

Text:
{text[:2000]}

Summary:"""
        return self.generate_text(prompt, max_tokens=300)
    
    def classify_genre(self, text):
        """Classify the genre of a book based on its description"""
        prompt = f"""Based on the following book description, classify its primary genre. Respond with ONLY the genre name (e.g., 'Fiction', 'Science Fiction', 'Mystery', 'Non-Fiction', 'Biography', etc.).

Book Description:
{text[:1000]}

Genre:"""
        response = self.generate_text(prompt, max_tokens=20)
        return response.strip()
    
    def analyze_sentiment(self, text):
        """Analyze sentiment of a book description"""
        prompt = f"""Analyze the sentiment and tone of the following book description in 2-3 sentences. Describe the emotional quality and overall vibe.

Book Description:
{text[:1000]}

Sentiment Analysis:"""
        return self.generate_text(prompt, max_tokens=100)
    
    def generate_recommendation(self, book_title, book_description, similar_book_title):
        """Generate a recommendation reason between two books"""
        prompt = f"""Explain why someone who read "{book_title}" would enjoy reading "{similar_book_title}". Base your explanation on the provided descriptions. Keep response to 1-2 sentences.

"{book_title}" Description:
{book_description[:500]}

Similar to "{similar_book_title}" which has similar themes.

Reason:"""
        return self.generate_text(prompt, max_tokens=100)
    
    def answer_question(self, question, context_books):
        """Answer a question about books using provided context"""
        context_text = "\n\n".join([
            f"Book: {book['title']}\nAuthor: {book['author']}\nDescription: {book['description']}"
            for book in context_books[:3]
        ])
        
        prompt = f"""Answer the following question using the provided book information. Be specific and reference the books when relevant.

Context Books:
{context_text}

Question: {question}

Answer:"""
        return self.generate_text(prompt, max_tokens=500)


# Singleton instance
_llm_manager = None

def get_llm_manager():
    """Get or create LLM manager singleton"""
    global _llm_manager
    if _llm_manager is None:
        _llm_manager = LLMManager()
    return _llm_manager


def summarize_text(text, max_length=200):
    """Convenience function to summarize text"""
    return get_llm_manager().summarize_text(text, max_length)


def classify_genre(text):
    """Convenience function to classify genre"""
    return get_llm_manager().classify_genre(text)


def analyze_sentiment(text):
    """Convenience function to analyze sentiment"""
    return get_llm_manager().analyze_sentiment(text)


def answer_question(question, context_books):
    """Convenience function to answer questions"""
    return get_llm_manager().answer_question(question, context_books)
