from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_user_message, show

load_dotenv()


def chat_stream(client, model, messages):
    params = {"model": model, "max_tokens": 1000, "messages": messages}

    with client.messages.stream(**params) as stream:
        for text in stream.text_stream:
            show("Received event", text, "yellow")

        final_message = stream.get_final_message()

        return final_message


def main() -> None:
    client = Anthropic()

    messages = []

    add_user_message(messages, "Write a 1 sentence description of a fake database")

    answer = chat_stream(client, MODEL, messages)

    show("Final answer", answer, "green")


if __name__ == "__main__":
    main()
