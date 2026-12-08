import json
import logging
from datetime import datetime

from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import APIException

from openai_agent import OpenAIAgent
from .models import Conversation, Event, Message

logger = logging.getLogger(__name__)
MAX_RETRIES = 3
MAX_HISTORY = 20


class AIServiceError(APIException):
    status_code = 502
    default_detail = "The AI service did not return a valid response."


def _call_with_retry(fn, *args):
    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            result = fn(*args)
            if result:
                return result
        except Exception as exc:
            last_error = exc
            logger.exception("AI call failed (attempt %s/%s)", attempt + 1, MAX_RETRIES)
    raise AIServiceError(detail=str(last_error) if last_error else None)


def _as_dict(value):
    logger.error("RAW AI RESPONSE TYPE: %s", type(value))
    logger.error("RAW AI RESPONSE: %r", value)

    if isinstance(value, dict):
        return value

    if hasattr(value, "model_dump"):
        return value.model_dump()

    if not isinstance(value, str):
        raise AIServiceError("The AI service returned a non-text response.")

    text = value.strip()

    # Remove Markdown code fences if the model added them.
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(
            line for line in lines
            if line.strip().lower() not in ("```", "```json")
        ).strip()

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        logger.exception("Could not parse AI response as JSON")
        raise AIServiceError(
            "The AI service returned invalid JSON."
        ) from exc

    if not isinstance(parsed, dict):
        raise AIServiceError(
            "The AI service returned an invalid response shape."
        )

    return parsed

def _to_datetime(data):
    try:
        year, month, day = [int(data.get(key) or 0) for key in ("year", "month", "day")]
        if not all((year, month, day)):
            return None
        naive = datetime(
            year,
            month,
            day,
            int(data.get("hours") or 0),
            int(data.get("minutes") or 0),
        )
        return timezone.make_aware(naive)
    except (TypeError, ValueError):
        return None


def _history(conversation):
    if not conversation:
        return ""
    messages = list(conversation.messages.order_by("-created_at", "-id")[:MAX_HISTORY])
    messages.reverse()
    return "\n".join(
        f"User: {message.user_prompt}\nAssistant: {message.ai_response}"
        for message in messages
    )


class MessageSerializer(serializers.ModelSerializer):
    confirm = serializers.BooleanField(write_only=True, required=False, default=False)
    # Legacy names accepted by the existing frontend.
    get_confirm = serializers.BooleanField(write_only=True, required=False)
    get_conversation = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Message
        fields = (
            "id", "conversation", "kind", "user_prompt", "confirm", "get_confirm",
            "get_conversation", "ai_response", "need_context", "need_confirm",
            "event_context", "event_datetime", "context", "created_at",
        )
        read_only_fields = (
            "id", "ai_response", "need_context", "need_confirm", "event_context",
            "event_datetime", "context", "created_at",
        )
        extra_kwargs = {
            "conversation": {"required": False, "allow_null": True},
            "kind": {"required": False, "default": Message.Kind.EVENT},
        }

    def create(self, validated_data):
        confirm = validated_data.pop("confirm", False)
        confirm = validated_data.pop("get_confirm", confirm)
        supplied_context = validated_data.pop("get_conversation", "")
        conversation = validated_data.get("conversation")
        user_prompt = validated_data["user_prompt"]
        history = _history(conversation) or supplied_context or "None"

        response = _as_dict(_call_with_retry(OpenAIAgent.get_response, user_prompt, history, confirm))
        extraction = {
            "day": response.get("day", 0),
            "month": response.get("month", 0),
            "year": response.get("year", 0),
            "hours": response.get("hours", 0),
            "minutes": response.get("minutes", 0),
            "event_context": response.get("event_context", 0),
        }

        if conversation is None:
            conversation = Conversation.objects.create()

        validated_data.update(
            conversation=conversation,
            ai_response=str(response.get("response", "")),
            need_context=bool(response.get("need_context", False)),
            need_confirm=bool(response.get("need_confirm", False)),
            event_context=str(response.get("event_context", extraction.get("event_context", ""))),
            event_datetime=_to_datetime(extraction),
            context=json.dumps(extraction),
        )

        message = super().create(validated_data)

        should_create_event = (
            message.event_context == "1"
            and not message.need_context
            and message.event_datetime is not None
        )

        if should_create_event:
            Event.objects.create(
                title=user_prompt,
                start=message.event_datetime,
                end=None,
                all_day=False,
                automated=True,
                conversation=message.conversation,
            )

            message.ai_response = f"Created event: {user_prompt}"
            message.need_confirm = False
            message.save(update_fields=["ai_response", "need_confirm"])

        return message


class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ("id", "created_at", "messages")

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = (
            "id",
            "title",
            "start",
            "end",
            "all_day",
            "automated",
            "conversation",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")