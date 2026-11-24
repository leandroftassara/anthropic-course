import base64
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_assistant_message, add_user_message, console, show

load_dotenv()

DATA_DIR = Path(__file__).parent / "data"
PDF_PATH = DATA_DIR / "lesson42.pdf"
TEXT_PATH = DATA_DIR / "lesson42.txt"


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

    for block in message.content:
        if block.type == "thinking":
            show("Thinking", block.thinking, "blue")
        elif block.type == "redacted_thinking":
            show("Thinking", "(redacted by the safety system)", "blue")

    return message.content


def show_answer(content):
    answer = ""
    sources = []

    for block in content:
        if block.type != "text":
            continue

        answer += block.text

        for citation in block.citations or []:
            sources.append(citation)
            answer += f" [{len(sources)}]"

    show("Answer", answer, "green")

    for number, citation in enumerate(sources, start=1):
        if citation.type == "page_location":
            location = f"pages {citation.start_page_number}-{citation.end_page_number}"
        elif citation.type == "char_location":
            location = (
                f"characters {citation.start_char_index}-{citation.end_char_index}"
            )
        else:
            location = citation.type

        show(
            f"[{number}] {citation.document_title} · {location}",
            citation.cited_text,
            "magenta",
        )


def ask(client, model, document, question):
    messages = []

    add_user_message(
        messages,
        [
            document,
            {
                "type": "text",
                "text": question,
            },
        ],
    )

    content = chat(client, model, messages)

    add_assistant_message(messages, content)

    show_answer(content)


def main() -> None:
    client = Anthropic()

    question = "How did Earth's atmosphere form?"

    # 1. PDF document
    file_bytes = base64.standard_b64encode(PDF_PATH.read_bytes()).decode("utf-8")

    pdf_document = {
        "type": "document",
        "source": {
            "type": "base64",
            "media_type": "application/pdf",
            "data": file_bytes,
        },
        "title": "earth.pdf",
        "citations": {"enabled": True},
    }

    console.rule("[bold]PDF document")
    ask(client, MODEL, pdf_document, question)

    # 2. Plain text
    article_text = TEXT_PATH.read_text()

    text_document = {
        "type": "document",
        "source": {
            "type": "text",
            "media_type": "text/plain",
            "data": article_text,
        },
        "title": "earth_article",
        "citations": {"enabled": True},
    }

    console.rule("[bold]Plain text document")
    ask(client, MODEL, text_document, question)


if __name__ == "__main__":
    main()
