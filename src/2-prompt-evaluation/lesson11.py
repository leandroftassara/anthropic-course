import json
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_assistant_message, add_user_message, show

load_dotenv()


def chat(messages, client, model, system=None, temperature=1.0, stop_sequences=None):
    params = {
        "model": model,
        "max_tokens": 1000,
        "messages": messages,
        "temperature": temperature,
    }
    if system:
        params["system"] = system
    if stop_sequences:
        params["stop_sequences"] = stop_sequences

    response = client.messages.create(**params)
    return response.content[0].text


def main() -> None:
    client = Anthropic()

    prompt = r"""
        Generate an evaluation dataset for a prompt evaluation. The dataset will be used to evaluate prompts that generate Python, JSON, or Regex specifically for AWS-related tasks. Generate an array of JSON objects, each representing task that requires Python, JSON, or a Regex to complete.

        Example output:
        ```json
        [
        \{
            "task": "Description of task",
        \},
        ...additional
        ]
        ```

        * Focus on tasks that can be solved by writing a single Python function, a single JSON object, or a single regex
        * Focus on tasks that do not require writing much code

        Please generate 3 objects.
    """

    messages = []

    add_user_message(messages, prompt)

    add_assistant_message(messages, "```json")

    answer = chat(messages, client, MODEL, stop_sequences=["```"])

    formatted_answer = json.loads(answer)

    show("Dataset", formatted_answer, "green")

    data_dir = Path(__file__).parent / "data"

    with open(data_dir / "dataset.json", "w") as f:
        json.dump(formatted_answer, f, indent=2)


if __name__ == "__main__":
    main()
