import json
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_assistant_message, add_user_message, show

load_dotenv()

CLIENT = Anthropic()


def chat(messages, system=None, temperature=1.0, stop_sequences=None):
    params = {
        "model": MODEL,
        "max_tokens": 1000,
        "messages": messages,
        "temperature": temperature,
    }
    if system:
        params["system"] = system
    if stop_sequences:
        params["stop_sequences"] = stop_sequences

    response = CLIENT.messages.create(**params)
    return response.content[0].text


def run_prompt(test_case):
    prompt = f"""
        Please solve the following task:

        {test_case["task"]}
    """

    messages = []
    add_user_message(messages, prompt)
    output = chat(messages)

    return output


def run_test_case(test_case):
    output = run_prompt(test_case)

    # TODO - grading
    score = 10

    return {"output": output, "test_case": test_case, "score": score}


def run_eval(dataset):
    results = []

    for test_case in dataset:
        result = run_test_case(test_case)
        results.append(result)

    return results


def main() -> None:
    data_dir = Path(__file__).parent / "data"

    with open(data_dir / "dataset.json", "r") as f:
        dataset = json.load(f)

        results = run_eval(dataset)

        show("Results", results, "green")


if __name__ == "__main__":
    main()
