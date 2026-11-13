import os
from datetime import datetime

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
        "tools": [get_current_datetime_schema],
    }
    if system:
        params["system"] = system
    if stop_sequences:
        params["stop_sequences"] = stop_sequences

    response = CLIENT.messages.create(**params)

    return response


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


def main() -> None:
    messages = []

    show("Messages", messages, "blue")

    # add_user_message(messages, "What is the exact time, formatted as HH:MM:SS?")

    # response = chat(messages)

    # show("Messages", messages, "blue")
    # show("Initial response", response, "green")

    # add_assistant_message(messages, response)

    # tool_block = None

    # for block in response:
    #     if block.type == "tool_use":
    #         tool_block = block

    # if tool_block is None:
    #     raise ValueError("Claude did not request a tool")

    # try:
    #     result = get_current_datetime(**tool_block.input)
    #     is_error = False
    # except (ValueError, TypeError) as e:
    #     result = str(e)
    #     is_error = True

    # add_user_message(
    #     messages,
    #     [
    #         {
    #             "type": "tool_result",
    #             "tool_use_id": tool_block.id,
    #             "content": result,
    #             "is_error": is_error,
    #         }
    #     ],
    # )

    # final_response = chat(messages)

    # show("Messages", messages, "blue")
    # show("Response", final_response, "green")


if __name__ == "__main__":
    main()
