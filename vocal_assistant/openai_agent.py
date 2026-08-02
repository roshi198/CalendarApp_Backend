from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel
from enum import Enum
from typing import Optional, ClassVar

import os

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

data_extraction_prompt = '''
    You are a personal assistant agent, specialized in finding out the day, month, year, hour, minutes, and context of the event specified by the user.
    You will be provided with user input based off an event (Ex. "Make an appointment with David on August 25th, 2026 at 6:00 pm.).
    If one or more pieces of info is missing for a date, give a response of 0. If the event context is missing, give a response of "". Keep other applicable info.
    Based on the user input and context, find the raw value of these parameters:
    
    - Day (e.g. 25th => 25)
    - Month (e.g August => 8)
    - Year (e.g. 2026)
    - Hour (e.g. 6:XX pm => 18) 
    - Minutes (e.g XX:30 ==> 30)
'''

class ContextExtraction(BaseModel):
    day: int
    month: int
    year: int
    hours: int
    minutes: int
    event_context: str

class OpenAIAgent:
    def get_response(command):
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a vocal assistant. Your goal is to provide a response to the user telling them have confirmed an event for them."},
                {"role": "user", "content": command}
            ]
        )

        assistant_reply = response.choices[0].message.content
        return assistant_reply

    def get_extraction(command):
        response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0,
        messages=[
            {"role": "system", "content": data_extraction_prompt},
            {"role": "user", "content": command}
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "extraction",
                "schema": {
                    "type": "object",
                    "properties": {
                        "day": {"type": "string"},
                        "month": {"type": "string"},
                        "year": {"type": "string"},
                        "hours": {"type": "string"},
                        "minutes": {"type": "string"},
                        "event_context": {"type": "string"}
                    },
                    "required": ["day", "month", "year", "hours", "minutes", "event_context"],
                    "additionalProperties": False
                },
                "strict": True   
            }
        }
        )


        assistant_reply = response.choices[0].message.content
        return assistant_reply