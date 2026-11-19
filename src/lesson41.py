import base64
import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty

load_dotenv()

console = Console()

FILE_PATH = Path(__file__).resolve().parent.parent / "data" / "lesson41.pdf"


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


def add_user_message(messages, content):
    user_message = {"role": "user", "content": content}
    messages.append(user_message)


def add_assistant_message(messages, text):
    assistant_message = {"role": "assistant", "content": text}
    messages.append(assistant_message)


def chat(client, model, messages, thinking=False, thinking_budget=1024):
    params = {
        "model": model,
        "max_tokens": 1000,
        "messages": messages,
    }

    if thinking:
        params["max_tokens"] = thinking_budget + 1000
        params["thinking"] = {
            "type": "enabled",
            "budget_tokens": thinking_budget,
        }

    message = client.messages.create(**params)

    show("API response", message, "yellow")

    answer = None
    for block in message.content:
        if block.type == "thinking":
            show("Thinking", block.thinking, "blue")
        elif block.type == "redacted_thinking":
            show("Thinking", "(redacted by the safety system)", "blue")
        elif block.type == "text":
            answer = block.text

    return answer


def main() -> None:
    ANTHROPIC_KEY = os.getenv("ANTHROPIC_KEY", None)

    if ANTHROPIC_KEY is None:
        raise ValueError("ANTHROPIC_KEY is not set")

    client = Anthropic(api_key=ANTHROPIC_KEY)
    model = "claude-haiku-4-5"

    file_bytes = base64.standard_b64encode(FILE_PATH.read_bytes()).decode("utf-8")

    messages = []

    # Same as the image in lesson 40, but with type "document"
    # and media type "application/pdf".
    add_user_message(
        messages,
        [
            {
                "type": "document",
                "source": {
                    "type": "base64",
                    "media_type": "application/pdf",
                    "data": file_bytes,
                },
            },
            {
                "type": "text",
                "text": "Summarize the document in one sentence",
            },
        ],
    )

    answer = chat(client, model, messages)

    add_assistant_message(messages, answer)

    show("Answer", answer, "green")


if __name__ == "__main__":
    main()
