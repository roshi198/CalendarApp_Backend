from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel
from enum import Enum
from typing import Optional, ClassVar
import datetime as dt
import os

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

response_prompt = f'''
    You are a vocal assistant. Your goal is to provide a response to the user to create/remove/modify an event for them.
    You will be provided with user input based off an event (Ex. "Make an appointment with [Name] on August 25th, 2026 at 6:00 pm.).
    Your response will be based off the current date and time provided: {dt.datetime.now().isoformat(timespec='minutes')}
    
    If more context is needed, modify your response to ask for more context. Set the need_context parameter to true to reflect this.
    - For example: If only the day of an event is provided, ask for clarification on if they want the current or different year or month.

    If the context is provided, ask them for confirmation of the action they want to execute. Set the need_confirm parameter to true and need_context to false to reflect this.

    Based on the user input and context, find the raw value of these parameters:
        
        - Day (e.g. 25th => 25, Twenty-fifth => 25)
        - Month (e.g August => 8) (This is important, raw value of the month, not the name)
        - Year (e.g. 2026)
        - Hour (e.g. 6:XX pm => 18) 
        - Minutes (e.g. XX:30 => 30)

    Base all of your answers from Your Previous Responses.

'''

context_prompt = f'''
    You are a context assistant. Your goal is to look at context provided by the user based on your previous responses in regards to seting/modifying/removing an event.

    If the message is unclear, respond with a question asking for clarification. Set need_context to True and need_confirm to False.

    If the message is clear and enough context is provided, set need_context to False and need_confirm to True.

'''

command_prompt = f'''
    You are a confirmation assistant. Your goal is to provide a confirmation to the user to create/remove/modify an event for them.
    You will be provided with user input based off a comfirmation of an event (Ex. "Yes." or "No.").
    Your confirmation will be based off the time, date, and event context provided by the user. (Ex. "Confirmed your appointment!")

    If the message is unclear, respond with a question asking for clarification. Set need_context to False and need_confirm to True.

    If the message is clear and confirmation is provided, set both need_context and need_confirm to False.

    For event_context variable, provide a number, not a string:
    
    - event_context:
        - If the conversation started with "Set an appointment" or similar phrasing, set it to 1.
        - If the conversation started with "Remove an appointment" or similar phrasing, set it to 2.
        - If the conversation started with "Modify an appointment" or similar phrasing, set it to 3.
        - If other wording is used that doesn't match the above options, or doesn't include specific instructions, set it to blank.

'''

data_extraction_prompt = '''
    You are a personal assistant agent, specialized in finding out the day, month, year, hour, minutes, and context of the event specified by the user.
    You will be provided with user input based off an event (Ex. "Make an appointment with [Name] on August 25th, 2026 at 6:00 pm.).
    If one or more pieces of info is missing for a date, give a response of 0. If the event context is missing, give a response of "". Keep other applicable info like the day, month, or year.
    Based on the user input and context, find the raw value of these parameters:
    
    - Day (e.g. 25th => 25)
    - Month (e.g August => 8)
    - Year (e.g. 2026)
    - Hour (e.g. 6:XX pm => 18) 
    - Minutes (e.g. XX:30 => 30)
    - Event Context:
        - If the user says "Set an appointment" or similar phrasing, set it to 1.
        - If the user says "Remove an appointment" or similar phrasing, set it to 2.
        - If the user says "Modify an appointment" or similar phrasing, set it to 3.
        - If other wording is used that doesn't match the above options, or doesn't include specific instructions, set it to blank.

    If more context is needed, set the need_context parameter to true. Otherwise, let it remain at false.
'''

class ContextExtraction(BaseModel):
    day: int
    month: int
    year: int
    hours: int
    minutes: int
    event_context: str

class OpenAIAgent:

    def get_response(user_command, user_context, confirm):
        prompt = ""
        command = command = f"Message: {user_command} Your Previous Responses: {user_context}"
        
        if (confirm):
             prompt = command_prompt
        elif (user_context != "None"):
             prompt = context_prompt
        else:
             prompt = response_prompt
        
        response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": command}
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "extraction",
                "schema": {
                    "type": "object",
                    "properties": {
                        "response": {"type": "string"},
                        "need_context": {"type": "boolean"},
                        "need_confirm": {"type": "boolean"},
                        "event_context": {"type": "integer"},
                        "day": {"type": "integer"},
                        "month": {"type": "integer"},
                        "year": {"type": "integer"},
                    },
                    "required": ["response", "need_context", "need_confirm", "event_context", "day", "month", "year"],
                    "additionalProperties": False
                },
                "strict": True   
            }
        }
        )

        assistant_reply = response.choices[0].message.content
        return assistant_reply

    def get_confirm(command, confirm_date):
            confirm = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": f"If the user's response is a confirmation, reply with a confirmation message stating you've set/removed/modified an event at {confirm_date}."},
                {"role": "user", "content": command}
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "extraction",
                    "schema": {
                        "type": "object",
                        "properties": {
                            "response": {"type": "string"}, 
                        },
                        "required": ["response"],
                        "additionalProperties": False
                    },
                    "strict": True   
                }
            }
            )
    
            assistant_reply = confirm.choices[0].message.content
            return assistant_reply

    def get_extraction(command, context):

        command = command = f"Message: {command} Your Previous Responses: {context}"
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
                        "day": {"type": "integer"},
                        "month": {"type": "integer"},
                        "year": {"type": "integer"},
                        "hours": {"type": "integer"},
                        "minutes": {"type": "integer"},
                        "event_context": {"type": "integer"},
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