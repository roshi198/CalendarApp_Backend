from django.db import models


class Conversation(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Conversation {self.pk}"


class Message(models.Model):
    class Kind(models.TextChoices):
        CALENDAR = "calendar", "Calendar"
        EVENT = "event", "Event"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.EVENT)
    user_prompt = models.TextField()
    ai_response = models.TextField()
    need_context = models.BooleanField(default=False)
    need_confirm = models.BooleanField(default=False)
    event_context = models.TextField(blank=True, default="")
    event_datetime = models.DateTimeField(null=True, blank=True)
    context = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"{self.kind} message {self.pk}"


class Event(models.Model):
    title = models.CharField(max_length=200)
    start = models.DateTimeField()
    end = models.DateTimeField(null=True, blank=True)
    all_day = models.BooleanField(default=False)
    automated = models.BooleanField(default=False)
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="events",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start", "id"]

    def __str__(self):
        return self.title
