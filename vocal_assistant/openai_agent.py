import datetime as dt
import os
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

load_dotenv(override=True)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


response_prompt = f"""
You are a personal calendar and automation assistant.
The current date and time is {dt.datetime.now().isoformat(timespec="minutes")}.

Interpret the user's request and return a structured event plan. The request
may describe dining, medical appointments, weddings, birthdays, concerts,
travel, work, school, personal events, or another kind of event.

Classify the request using one of these event types:
dining, medical, wedding, birthday, concert, travel, work, school, personal,
or other.

Extract the date and time when provided. Missing numeric date/time values must
be 0. Do not return booleans, words, or empty strings for numeric fields.

Extract shared information such as the event title, location, people involved,
party size, invitee request, and preferred booking method.

Use event_notes for event-specific information:
- dining: restaurant, cuisine, party size, reservation preference
- medical: doctor, clinic, specialty, appointment reason
- wedding: couple, venue, ceremony time, reception time
- birthday: person celebrated, venue, guests
- concert: artist, venue, ticket count, seat preference
- travel: destination, departure location, transportation, confirmation number

If the user says "all my close friends", set invitee_query to "close friends"
and leave invitee_names empty. Never invent contact names or contact details.

The assistant does not perform external actions itself. It only returns the
plan and the next confirmation step for the application.

The application must ask for confirmation before contacting people, calling a
business, sending a text, booking a reservation, purchasing tickets, or
modifying/deleting an event.

Base your response on the user's previous responses when they are provided.
"""


context_prompt = """
You are continuing a calendar automation conversation.

Use the previous responses and the new user message together. Preserve details
that were already established, including the event type, date, time, location,
party size, and invitees.

If required information is missing, ask for only the next necessary detail and
set need_context to true.

If enough information is available, summarize the proposed action and set
need_confirm to true. Do not claim that an external action has already been
completed.
"""


command_prompt = """
The user is responding to a proposed calendar automation.

Determine whether the user confirmed or rejected the proposed action. If the
user confirmed it, provide a brief confirmation and set need_context and
need_confirm to false. If the response is unclear, keep need_confirm true.

Use the previous responses and context as the source of truth. Preserve the
original event_type, event_context, date, time, location, restaurant,
invitees, and party size when the user says yes, correct, or confirms.
Do not reset event_context to 0 merely because the latest message is short.

Never claim that a phone call, text, reservation, ticket purchase, or calendar
update succeeded unless the application has separately reported success.
"""


data_extraction_prompt = """
Extract only the calendar date, time, and event context from the supplied
message and context.

Return 0 for an unknown numeric value. Return event_context as:
0 = unknown, 1 = create, 2 = remove, 3 = modify.

All date and time fields must be integers. Never return true, false, names of
months, or descriptive words in numeric fields.
"""


class CalendarEvent(BaseModel):
    response: str
    need_context: bool
    need_confirm: bool
    event_context: int

    event_type: Literal[
        "dining",
        "medical",
        "wedding",
        "birthday",
        "concert",
        "travel",
        "work",
        "school",
        "personal",
        "other",
    ]

    event_title: str
    day: int
    month: int
    year: int
    hours: int
    minutes: int

    location_query: str
    service_provider: str
    party_size: int
    invitee_query: str
    invitee_names: list[str]

    booking_method: Literal["call", "text", "online", "none"]
    event_notes: str

    next_action: Literal[
        "ask_for_details",
        "confirm_location",
        "confirm_party_size",
        "confirm_invitees",
        "choose_booking_method",
        "ready_to_execute",
    ]


class ConfirmResponse(BaseModel):
    response: str


class ContextExtraction(BaseModel):
    day: int
    month: int
    year: int
    hours: int
    minutes: int
    event_context: int


class OpenAIAgent:
    @staticmethod
    def get_response(user_command, user_context, confirm):
        if confirm:
            prompt = command_prompt
        elif user_context and user_context != "None":
            prompt = context_prompt
        else:
            prompt = response_prompt

        command = (
            f"Message: {user_command}\n"
            f"Previous responses and context: {user_context or 'None'}"
        )

        response = client.responses.parse(
            model="gpt-6.2-astra",
            input=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": command},
            ],
            text_format=CalendarEvent,
        )

        return response.output_parsed

    @staticmethod
    def get_confirm(command, confirm_date):
        response = client.responses.parse(
            model="gpt-6.2-astra",
            input=[
                {
                    "role": "system",
                    "content": (
                        "Respond to the user's confirmation about the proposed "
                        f"calendar action at {confirm_date}."
                    ),
                },
                {"role": "user", "content": command},
            ],
            text_format=ConfirmResponse,
        )

        return response.output_parsed

    @staticmethod
    def get_extraction(command, context):
        """Legacy compatibility method for older serializers."""
        command_text = (
            f"Message: {command}\n"
            f"Previous responses and context: {context or 'None'}"
        )

        response = client.responses.parse(
            model="gpt-6.2-astra",
            input=[
                {"role": "system", "content": data_extraction_prompt},
                {"role": "user", "content": command_text},
            ],
            text_format=ContextExtraction,
        )

        return response.output_parsed
