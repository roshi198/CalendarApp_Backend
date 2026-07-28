from django.db import models
import string
import random

# Create your models here.
class Room(models.Model):
    user_prompt = models.CharField(max_length=50, unique=False)
    ai_response = models.TextField(max_length=100, default="", null=True)
    created_at = models.DateTimeField(auto_now_add=True)

