import os

from anthropic import Anthropic
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty

load_dotenv()

console = Console()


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


def add_user_message(messages, text):
    user_message = {"role": "user", "content": text}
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

    messages = []

    add_user_message(messages, "Define quantum computing in one sentence")

    answer = chat(client, model, messages, thinking=True)

    add_assistant_message(messages, answer)

    add_user_message(messages, "Write another sentence")

    final_answer = chat(client, model, messages, thinking=True)

    add_assistant_message(messages, final_answer)

    show("Messages", messages, "magenta")
    show("First answer", answer, "green")
    show("Second answer", final_answer, "green")


if __name__ == "__main__":
    main()
