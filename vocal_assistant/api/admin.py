from django.contrib import admin

from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at")
    ordering = ("-created_at",)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "kind", "conversation", "need_context", "need_confirm", "created_at")
    list_filter = ("kind", "need_context", "need_confirm")
    search_fields = ("user_prompt", "ai_response", "event_context")
    ordering = ("-created_at",)
