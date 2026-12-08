from django.http import JsonResponse
from rest_framework import generics

from .models import Conversation, Event, Message
from .serializers import (
    ConversationSerializer,
    EventSerializer,
    MessageSerializer,
)


class ConversationView(generics.ListCreateAPIView):
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer


class MessageView(generics.CreateAPIView):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer


class EventListCreateView(generics.ListCreateAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer


def _message_payload():
    messages = list(Message.objects.select_related("conversation").all())
    payload = MessageSerializer(messages, many=True).data

    for item, message in zip(payload, messages):
        item["day"] = message.event_datetime.day if message.event_datetime else 0
        item["month"] = message.event_datetime.month if message.event_datetime else 0
        item["year"] = message.event_datetime.year if message.event_datetime else 0
        item["hours"] = message.event_datetime.hour if message.event_datetime else 0
        item["minutes"] = message.event_datetime.minute if message.event_datetime else 0
        item["context"] = message.event_context

    return payload


def requests_json(request):
    messages = _message_payload()
    return JsonResponse({
        "voice_requests": messages,
        "requests": messages,
    })


def response_json(request):
    messages = _message_payload()
    return JsonResponse({
        "responses": messages,
        "voice_responses": messages,
    })