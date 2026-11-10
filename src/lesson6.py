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


def chat(client, model, messages, system=None, temperature=0.0):
    params = {
        "model": model,
        "max_tokens": 1000,
        "messages": messages,
        "temperature": temperature,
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

    add_user_message(messages, "Give me one original movie idea")

    first_answer = chat(client, model, messages)

    show("First answer (temperature 0)", first_answer, "green")

    second_answer = chat(client, model, messages, temperature=1.0)

    show("Second answer (temperature 1)", second_answer, "green")

    third_answer = chat(client, model, messages)

    show("Third answer (temperature 0)", third_answer, "green")

    last_answer = chat(client, model, messages, temperature=1.0)

    show("Last answer (temperature 1)", last_answer, "green")


if __name__ == "__main__":
    main()
