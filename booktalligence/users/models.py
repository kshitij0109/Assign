"""
Models for the users app - User management and authentication
"""
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Extended User model for future custom fields (API keys, preferences, etc.)
    """
    api_key = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Optional API key for programmatic access"
    )
    preferred_language = models.CharField(
        max_length=10,
        default='en',
        help_text="User's preferred language"
    )
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.get_full_name() or self.username}"
