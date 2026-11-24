import ast
import json
import re
from pathlib import Path
from statistics import mean

from anthropic import Anthropic
from dotenv import load_dotenv

from shared import MODEL, add_assistant_message, add_user_message, show

load_dotenv()

CLIENT = Anthropic()


def grade_by_model(test_case, output):
    eval_prompt = f"""
    You are an expert code reviewer. Evaluate this AI-generated solution.
    
    Task: {test_case["task"]}
    Solution: {output}
    
    Provide your evaluation as a structured JSON object with:
    - "strengths": An array of 1-3 key strengths
    - "weaknesses": An array of 1-3 key areas for improvement  
    - "reasoning": A concise explanation of your assessment
    - "score": A number between 1-10
    """

    messages = []
    add_user_message(messages, eval_prompt)
    add_assistant_message(messages, "```json")

    eval_text = chat(messages, stop_sequences=["```"])
    return json.loads(eval_text)


def chat(messages, system=None, temperature=0.1, stop_sequences=None):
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

        * Respond only with Python, JSON, or a plain Regex
        * Do not add any comments or commentary or explanation
    """

    messages = []
    add_user_message(messages, prompt)
    add_assistant_message(messages, "```code")
    output = chat(messages, stop_sequences=["```"])

    return output


def run_eval(dataset):
    results = []

    for test_case in dataset:
        result = run_test_case(test_case)
        results.append(result)

    average_score = mean([result["final_score"] for result in results])
    show("Average score", average_score, "blue")

    return results


def run_test_case(test_case):
    output = run_prompt(test_case)
    model_grade = grade_by_model(test_case, output)
    model_score = model_grade["score"]
    syntax_score = grade_syntax(output, test_case)

    score = (model_score + syntax_score) / 2

    return {
        "output": output,
        "test_case": test_case,
        "model_score": model_score,
        "syntax_score": syntax_score,
        "final_score": score,
    }


def grade_syntax(output, test_case):
    test_format = test_case["format"]

    if test_format == "python":
        return validate_python(output)
    elif test_format == "json":
        return validate_json(output)
    elif test_format == "regex":
        return validate_regex(output)

    return 0


def validate_json(text):
    try:
        json.loads(text.strip())
        return 10
    except json.JSONDecodeError:
        return 0


def validate_python(text):
    try:
        ast.parse(text.strip())
        return 10
    except SyntaxError:
        return 0


def validate_regex(text):
    try:
        re.compile(text.strip())
        return 10
    except re.error:
        return 0


def main() -> None:
    data_dir = Path(__file__).parent / "data"

    with open(data_dir / "dataset.json", "r") as f:
        dataset = json.load(f)

    results = run_eval(dataset)

    show("Results", results, "green")


if __name__ == "__main__":
    main()
