from django.db import models
import string
import random

# Create your models here.
class Room(models.Model):
    user_prompt = models.CharField(max_length=50, unique=False)
    get_conversation = models.TextField(max_length=500, unique=False)
    get_confirm = models.BooleanField()
    ai_response = models.TextField(max_length=100, default="", null=True)
    need_context = models.BooleanField()
    need_confirm = models.BooleanField()
    day = models.CharField(null=True)
    month = models.CharField(null=True)
    year = models.CharField(null=True)
    event_context = models.CharField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Response(models.Model):
    user_prompt = models.CharField(max_length=50, unique=False)
    get_conversation = models.TextField(max_length=500, unique=False)
    context = models.TextField(max_length=100, default="", null=True)
    day = models.CharField(null=True)
    month = models.CharField(null=True)
    year = models.CharField(null=True)
    hours = models.CharField(null=True)
    minutes = models.CharField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
