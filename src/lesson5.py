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


def chat(client, model, messages, system=None):
    params = {
        "model": model,
        "max_tokens": 1000,
        "messages": messages,
    }

    if system:
        params["system"] = system

    message = client.messages.create(**params)

    # show("API response", message, "yellow")

    for block in message.content:
        if block.type == "text":
            return block.text


def main() -> None:
    ANTHROPIC_KEY = os.getenv("ANTHROPIC_KEY", None)

    if ANTHROPIC_KEY is None:
        raise ValueError("ANTHROPIC_KEY is not set")

    client = Anthropic(api_key=ANTHROPIC_KEY)
    model = "claude-haiku-4-5"

    messages = []

    add_user_message(messages, "How do I solve 5x + 2 = 3 for x?")

    answer = chat(client, model, messages)

    show("First answer", answer, "green")

    system_prompt = """
        You are a patient math tutor.
        Do not directly answer a student's questions.
        Guide them to a solution step by step.
    """

    final_answer = chat(client, model, messages, system=system_prompt)

    show("Second answer", final_answer, "green")


if __name__ == "__main__":
    main()
