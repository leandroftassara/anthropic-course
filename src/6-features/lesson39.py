from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_assistant_message, add_user_message, show

load_dotenv()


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

    messages = []

    add_user_message(messages, "Define quantum computing in one sentence")

    answer = chat(client, MODEL, messages, thinking=True)

    add_assistant_message(messages, answer)

    add_user_message(messages, "Write another sentence")

    final_answer = chat(client, MODEL, messages, thinking=True)

    add_assistant_message(messages, final_answer)

    show("Messages", messages, "magenta")
    show("First answer", answer, "green")
    show("Second answer", final_answer, "green")


if __name__ == "__main__":
    main()
