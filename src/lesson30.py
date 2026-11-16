import os
from pathlib import Path

from anthropic import Anthropic
from anthropic.types import Message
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

# Pasta do projeto (um nível acima de src/). Todo caminho que o Claude pedir
# é resolvido a partir daqui, e nada fora dela pode ser lido ou escrito.
PROJECT_ROOT = Path(__file__).resolve().parent.parent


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


def chat(messages):
    return CLIENT.messages.create(
        model=MODEL,
        max_tokens=4000,
        messages=messages,
        temperature=0.1,
        tools=[
            {"type": "text_editor_20250728", "name": "str_replace_based_edit_tool"},
        ],
    )


def run_tools(message):
    tool_requests = [block for block in message.content if block.type == "tool_use"]
    tool_result_blocks = []

    for tool_request in tool_requests:
        try:
            tool_output = run_tool(tool_request.name, tool_request.input)
            tool_result_block = {
                "type": "tool_result",
                "tool_use_id": tool_request.id,
                "content": tool_output,
                "is_error": False,
            }
        except (ValueError, TypeError, OSError) as e:
            tool_result_block = {
                "type": "tool_result",
                "tool_use_id": tool_request.id,
                "content": f"Error: {e}",
                "is_error": True,
            }

        tool_result_blocks.append(tool_result_block)

    return tool_result_blocks


def run_tool(tool_name, tool_input):
    if tool_name == "str_replace_based_edit_tool":
        return run_text_editor(**tool_input)
    raise ValueError(f"Unknown tool: {tool_name}")


def run_conversation(messages):
    while True:
        response = chat(messages)
        add_assistant_message(messages, response)

        if response.stop_reason != "tool_use":
            break

        tool_results = run_tools(response)
        add_user_message(messages, tool_results)

    return messages


def run_text_editor(command, path, **params):
    show("Text editor", f"{command} {path}", "magenta")

    if command == "view":
        return view(path, **params)
    elif command == "create":
        return create(path, **params)
    elif command == "str_replace":
        return str_replace(path, **params)
    elif command == "insert":
        return insert(path, **params)
    raise ValueError(f"Unknown command: {command}")


def resolve_path(path):
    full_path = (PROJECT_ROOT / path.lstrip("/")).resolve()
    if not full_path.is_relative_to(PROJECT_ROOT):
        raise ValueError(f"Path is outside the project: {path}")
    return full_path


def view(path, view_range=None):
    full_path = resolve_path(path)

    if full_path.is_dir():
        entries = sorted(entry.name for entry in full_path.iterdir())
        return "\n".join(entries)

    lines = full_path.read_text().splitlines()
    start, end = 1, len(lines)
    if view_range:
        start = view_range[0]
        if view_range[1] != -1:
            end = view_range[1]

    numbered = [f"{number}: {lines[number - 1]}" for number in range(start, end + 1)]
    return "\n".join(numbered)


def create(path, file_text):
    full_path = resolve_path(path)
    if full_path.exists():
        raise ValueError(f"File already exists: {path}")

    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(file_text)
    return f"File created: {path}"


def str_replace(path, old_str, new_str=""):
    full_path = resolve_path(path)
    content = full_path.read_text()

    count = content.count(old_str)
    if count == 0:
        raise ValueError("old_str was not found in the file")
    if count > 1:
        raise ValueError(f"old_str appears {count} times; it must be unique")

    full_path.write_text(content.replace(old_str, new_str))
    return f"File edited: {path}"


def insert(path, insert_line, insert_text):
    full_path = resolve_path(path)
    lines = full_path.read_text().splitlines(keepends=True)

    if insert_line < 0 or insert_line > len(lines):
        raise ValueError(f"insert_line must be between 0 and {len(lines)}")

    if not insert_text.endswith("\n"):
        insert_text += "\n"
    lines.insert(insert_line, insert_text)
    full_path.write_text("".join(lines))
    return f"Text inserted at line {insert_line}: {path}"


def main() -> None:
    messages = []

    add_user_message(
        messages,
        "Create a src/lesson30-response.py file with a function to calculate pi to the 5th digit.",
    )

    run_conversation(messages)

    show("Messages", messages, "blue")


if __name__ == "__main__":
    main()
