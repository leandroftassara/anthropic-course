import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty

load_dotenv()

console = Console()

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
FILE_PATH = DATA_DIR / "lesson46.csv"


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


def add_assistant_message(messages, content):
    assistant_message = {"role": "assistant", "content": content}
    messages.append(assistant_message)


def upload(client, path):
    with open(path, "rb") as f:
        file_metadata = client.files.upload(file=(path.name, f, "text/csv"))

    show("Uploaded file", file_metadata, "yellow")

    return file_metadata


def download_file(client, file_id):
    metadata = client.files.retrieve_metadata(file_id)
    content = client.files.download(file_id)

    output_path = DATA_DIR / f"lesson46-{Path(metadata.filename).name}"
    content.write_to_file(output_path)

    show("Downloaded file", str(output_path), "green")


def chat(client, model, messages, tools=None):
    params = {
        "model": model,
        "max_tokens": 4000,
        "messages": messages,
    }

    if tools:
        params["tools"] = tools

    message = client.messages.create(**params)

    show("API response", message, "yellow")

    return message.content


def show_blocks(client, content):
    for block in content:
        if block.type == "text":
            show("Text", block.text, "green")

        elif block.type == "server_tool_use":
            show(f"Server tool use · {block.name}", block.input, "cyan")

        elif block.type == "bash_code_execution_tool_result":
            result = block.content

            if result.type != "bash_code_execution_result":
                show("Code execution error", result, "red")
                continue

            output = f"return code: {result.return_code}\n\n{result.stdout}"
            if result.stderr:
                output += f"\n\nstderr:\n{result.stderr}"
            show("Code execution result", output, "magenta")

            for output_block in result.content:
                if output_block.type == "bash_code_execution_output":
                    download_file(client, output_block.file_id)

        else:
            show(block.type, block, "blue")


def main() -> None:
    ANTHROPIC_KEY = os.getenv("ANTHROPIC_KEY", None)

    if ANTHROPIC_KEY is None:
        raise ValueError("ANTHROPIC_KEY is not set")

    client = Anthropic(api_key=ANTHROPIC_KEY)
    model = "claude-haiku-4-5"

    file_metadata = upload(client, FILE_PATH)

    messages = []

    add_user_message(
        messages,
        [
            {
                "type": "text",
                "text": """Run a detailed analysis to determine major drivers of churn.
                Your final output should include at least one detailed plot summarizing your findings.""",
            },
            {"type": "container_upload", "file_id": file_metadata.id},
        ],
    )

    content = chat(
        client,
        model,
        messages,
        tools=[{"type": "code_execution_20250825", "name": "code_execution"}],
    )

    add_assistant_message(messages, content)

    show_blocks(client, content)


if __name__ == "__main__":
    main()
