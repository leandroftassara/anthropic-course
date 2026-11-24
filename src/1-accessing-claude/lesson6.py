from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_user_message, show

load_dotenv()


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
    client = Anthropic()

    messages = []

    add_user_message(messages, "Give me one original movie idea")

    first_answer = chat(client, MODEL, messages)

    show("First answer (temperature 0)", first_answer, "green")

    second_answer = chat(client, MODEL, messages, temperature=1.0)

    show("Second answer (temperature 1)", second_answer, "green")

    third_answer = chat(client, MODEL, messages)

    show("Third answer (temperature 0)", third_answer, "green")

    last_answer = chat(client, MODEL, messages, temperature=1.0)

    show("Last answer (temperature 1)", last_answer, "green")


if __name__ == "__main__":
    main()
