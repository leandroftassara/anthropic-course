from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_assistant_message, add_user_message, show

load_dotenv()


def chat(client, model, messages, stop_sequences=None):
    params = {"model": model, "max_tokens": 1000, "messages": messages}

    if stop_sequences:
        params["stop_sequences"] = stop_sequences

    message = client.messages.create(**params)

    # show("API response", message, "yellow")

    for block in message.content:
        if block.type == "text":
            return block.text


def main() -> None:
    client = Anthropic()

    messages = []

    add_user_message(messages, "Generate a very short event bridge rule as json")
    add_assistant_message(messages, "```json")

    show("Messages", messages, "red")

    answer = chat(client, MODEL, messages, stop_sequences=["```"])

    show("Final answer", answer, "green")


if __name__ == "__main__":
    main()
