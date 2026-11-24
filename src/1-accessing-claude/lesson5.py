from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_user_message, show

load_dotenv()


def chat(client, model, messages, system=None):
    params = {
        "model": model,
        "max_tokens": 1000,
        "messages": messages,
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

    add_user_message(messages, "How do I solve 5x + 2 = 3 for x?")

    answer = chat(client, MODEL, messages)

    show("First answer", answer, "green")

    system_prompt = """
        You are a patient math tutor.
        Do not directly answer a student's questions.
        Guide them to a solution step by step.
    """

    final_answer = chat(client, MODEL, messages, system=system_prompt)

    show("Second answer", final_answer, "green")


if __name__ == "__main__":
    main()
