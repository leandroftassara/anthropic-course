from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_assistant_message, add_user_message, show

load_dotenv()


def chat(client, model, messages):
    message = client.messages.create(
        model=model,
        max_tokens=1000,
        messages=messages,
    )

    show("API response", message, "yellow")

    for block in message.content:
        if block.type == "text":
            return block.text


def main() -> None:
    client = Anthropic()

    messages = []

    add_user_message(messages, "Define quantum computing in one sentence")

    answer = chat(client, MODEL, messages)

    add_assistant_message(messages, answer)

    add_user_message(messages, "Write another sentence")

    final_answer = chat(client, MODEL, messages)

    add_assistant_message(messages, final_answer)

    show("Messages", messages, "magenta")
    show("First answer", answer, "green")
    show("Second answer", final_answer, "green")


if __name__ == "__main__":
    main()
