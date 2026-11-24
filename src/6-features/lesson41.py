import base64
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_assistant_message, add_user_message, show

load_dotenv()

FILE_PATH = Path(__file__).parent / "data" / "lesson41.pdf"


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
    client = Anthropic()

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

    answer = chat(client, MODEL, messages)

    add_assistant_message(messages, answer)

    show("Answer", answer, "green")


if __name__ == "__main__":
    main()
