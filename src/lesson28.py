import calendar
import json
import os
from datetime import datetime, timedelta

from anthropic import Anthropic
from anthropic.types import Message, ToolParam
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty

load_dotenv()

console = Console()

ANTHROPIC_KEY = os.getenv("ANTHROPIC_KEY", None)

if ANTHROPIC_KEY is None:
    raise ValueError("ANTHROPIC_KEY is not set")

CLIENT = Anthropic(api_key=ANTHROPIC_KEY)
MODEL = "claude-haiku-4-5"


def show(title, content, color="cyan"):
    if not isinstance(content, str):
        content = Pretty(content)
    console.print(
        Panel(
            content,
            title=f"[bold {color}]{title}[/]",
            title_align="left",
            border_style=color,
        )
    )


def add_user_message(messages, message):
    user_message = {
        "role": "user",
        "content": message.content if isinstance(message, Message) else message,
    }
    messages.append(user_message)


def add_assistant_message(messages, message):
    assistant_message = {
        "role": "assistant",
        "content": message.content if isinstance(message, Message) else message,
    }
    messages.append(assistant_message)


def chat(messages, system=None, temperature=0.1, stop_sequences=None):
    params = {
        "model": MODEL,
        "max_tokens": 1000,
        "messages": messages,
        "temperature": temperature,
        "tools": [
            get_current_datetime_schema,
            add_duration_to_datetime_schema,
            set_reminder_schema,
        ],
    }
    if system:
        params["system"] = system
    if stop_sequences:
        params["stop_sequences"] = stop_sequences

    response = CLIENT.messages.create(**params)

    return response


def run_tools(message):
    tool_requests = [block for block in message.content if block.type == "tool_use"]
    tool_result_blocks = []

    for tool_request in tool_requests:
        try:
            tool_output = run_tool(tool_request.name, tool_request.input)
            tool_result_block = {
                "type": "tool_result",
                "tool_use_id": tool_request.id,
                "content": json.dumps(tool_output),
                "is_error": False,
            }
        except (ValueError, TypeError, OverflowError) as e:
            tool_result_block = {
                "type": "tool_result",
                "tool_use_id": tool_request.id,
                "content": f"Error: {e}",
                "is_error": True,
            }

        tool_result_blocks.append(tool_result_block)

    return tool_result_blocks


def run_tool(tool_name, tool_input):
    if tool_name == "get_current_datetime":
        return get_current_datetime(**tool_input)
    elif tool_name == "add_duration_to_datetime":
        return add_duration_to_datetime(**tool_input)
    elif tool_name == "set_reminder":
        return set_reminder(**tool_input)


def run_conversation(messages):
    while True:
        response = chat(messages)
        add_assistant_message(messages, response)

        if response.stop_reason != "tool_use":
            break

        tool_results = run_tools(response)
        add_user_message(messages, tool_results)

    return messages


def text_from_message(message):
    return "\n".join([block.text for block in message.content if block.type == "text"])


def get_current_datetime(date_format="%Y-%m-%d %H:%M:%S"):
    if not date_format:
        raise ValueError("date_format cannot be empty")
    return datetime.now().strftime(date_format)


get_current_datetime_schema = ToolParam(
    {
        "name": "get_current_datetime",
        "description": "Returns the current local date and time of the server, formatted as a string. Use this whenever the answer depends on the current date or time (e.g., 'what time is it?', 'what's today's date?', or computing how long until a deadline). The time comes from the server's local clock and timezone, not the user's, and no timezone offset is included unless the format string asks for one (e.g., %z or %Z). Returns a single string such as '2026-11-13 16:03:00'.",
        "input_schema": {
            "type": "object",
            "properties": {
                "date_format": {
                    "type": "string",
                    "description": "A Python strftime format string that controls the output. Common directives: %Y (4-digit year), %m (month 01-12), %d (day 01-31), %H (hour 00-23), %I (hour 01-12), %M (minute), %S (second), %p (AM/PM), %A (weekday name), %B (month name), %z (UTC offset), %Z (timezone name). Examples: '%Y-%m-%d' → '2026-11-13'; '%A, %B %d, %Y' → 'Friday, November 13, 2026'; '%I:%M %p' → '04:03 PM'. Leave it out to use the default format.",
                    "default": "%Y-%m-%d %H:%M:%S",
                    "minLength": 1,
                }
            },
            "required": [],
            "additionalProperties": False,
        },
    }
)


def add_duration_to_datetime(
    datetime_str, duration=0, unit="days", input_format="%Y-%m-%d"
):
    date = datetime.strptime(datetime_str, input_format)

    if unit == "seconds":
        new_date = date + timedelta(seconds=duration)
    elif unit == "minutes":
        new_date = date + timedelta(minutes=duration)
    elif unit == "hours":
        new_date = date + timedelta(hours=duration)
    elif unit == "days":
        new_date = date + timedelta(days=duration)
    elif unit == "weeks":
        new_date = date + timedelta(weeks=duration)
    elif unit in ("months", "years"):
        months = duration if unit == "months" else duration * 12
        total_months = date.month - 1 + months
        year = date.year + total_months // 12
        month = total_months % 12 + 1
        last_day = calendar.monthrange(year, month)[1]
        new_date = date.replace(year=year, month=month, day=min(date.day, last_day))
    else:
        raise ValueError(f"Unsupported time unit: {unit}")

    return new_date.strftime("%A, %B %d, %Y %I:%M:%S %p")


add_duration_to_datetime_schema = ToolParam(
    {
        "name": "add_duration_to_datetime",
        "description": "Adds a duration to a given date and returns the resulting date and time. Use this for any date arithmetic (e.g., 'what date is 177 days after Jan 1st, 2050?', 'what's the date 3 months from today?') instead of calculating it yourself. When adding months or years, if the resulting month is shorter, the day is clamped to its last day (e.g., Jan 31 + 1 month = Feb 28 or 29). Returns a string such as 'Monday, June 27, 2050 12:00:00 AM'.",
        "input_schema": {
            "type": "object",
            "properties": {
                "datetime_str": {
                    "type": "string",
                    "description": "The starting date, written in the format given by input_format (by default '%Y-%m-%d', e.g., '2050-01-01').",
                },
                "duration": {
                    "type": "integer",
                    "description": "How many units to add. Use a negative number to go back in time.",
                },
                "unit": {
                    "type": "string",
                    "enum": [
                        "seconds",
                        "minutes",
                        "hours",
                        "days",
                        "weeks",
                        "months",
                        "years",
                    ],
                    "description": "The unit of the duration.",
                    "default": "days",
                },
                "input_format": {
                    "type": "string",
                    "description": "A Python strptime format string describing datetime_str (e.g., '%Y-%m-%d' or '%Y-%m-%d %H:%M:%S'). Leave it out when datetime_str is in '%Y-%m-%d' format.",
                    "default": "%Y-%m-%d",
                },
            },
            "required": ["datetime_str", "duration"],
            "additionalProperties": False,
        },
    }
)


def set_reminder(content, timestamp):
    return None


set_reminder_schema = ToolParam(
    {
        "name": "set_reminder",
        "description": "Sets a reminder for the user at a specific date and time. Use this when the user asks to be reminded of something. If the user gives a relative date (e.g., '177 days after Jan 1st'), first calculate the exact date with add_duration_to_datetime, then call this tool with the result.",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "What the user should be reminded of (e.g., 'Doctor's appointment').",
                },
                "timestamp": {
                    "type": "string",
                    "description": "The exact date and time of the reminder, in '%Y-%m-%d %H:%M:%S' format (e.g., '2050-06-27 09:00:00'). If the user gives no time, use '00:00:00'.",
                },
            },
            "required": ["content", "timestamp"],
            "additionalProperties": False,
        },
    }
)


def main() -> None:
    messages = []

    add_user_message(
        messages,
        "Set a reminder for my doctors appointment. Its 177 days after Jan 1st, 2050.",
    )

    run_conversation(messages)

    show("Messages", messages, "blue")


if __name__ == "__main__":
    main()
