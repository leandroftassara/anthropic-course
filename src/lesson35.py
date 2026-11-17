import math
import os
import re

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty
from voyageai.client import Client

load_dotenv()

console = Console()

VOYAGE_KEY = os.getenv("VOYAGE_KEY", None)

if VOYAGE_KEY is None:
    raise ValueError("VOYAGE_KEY is not set")

CLIENT = Client(api_key=VOYAGE_KEY)

USE_FAKE_EMBEDDINGS = True

DOCUMENT = """## Section 1: Medical Research
This year saw significant strides in our understanding of XDR-47, a 'bug' we have not seen before.

## Section 2: Software Engineering
This division dedicated significant effort to studying various infection vectors in our distributed systems"""


def show(title, content, color="cyan"):
    if not isinstance(content, str):
        content = Pretty(content)
    console.print(
        Panel(
            content,
            title=f"[bold {color}]{title}[/]",
            title_align="left",
            border_style=color,
        )
    )


def chunk_by_section(document_text):
    pattern = r"\n## "
    return re.split(pattern, document_text)


def generate_embeddings(texts, model="voyage-3-large", input_type="query"):
    result = CLIENT.embed(texts, model=model, input_type=input_type)
    return result.embeddings


def generate_fake_embeddings(texts, input_type="query"):
    embeddings = []
    for text in texts:
        if input_type == "query":
            embedding = [0.1, 0.89]
        elif "Medical Research" in text:
            embedding = [0.97, 0.34]
        elif "Software Engineering" in text:
            embedding = [0.30, 0.97]
        else:
            raise ValueError(f"No fake embedding for this text: {text[:40]}")
        embeddings.append(normalize(embedding))
    return embeddings


def normalize(embedding):
    norm = math.sqrt(sum(x * x for x in embedding))
    return [x / norm for x in embedding]


def preview(embedding, size=10):
    numbers = ", ".join(str(number) for number in embedding[:size])
    if len(embedding) > size:
        return f"[{numbers}, ...]"
    return f"[{numbers}]"


def cosine_similarity(a, b):
    dot_product = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot_product / (norm_a * norm_b)


def main() -> None:
    embed = generate_fake_embeddings if USE_FAKE_EMBEDDINGS else generate_embeddings

    chunks = chunk_by_section(DOCUMENT)
    chunk_embeddings = embed(chunks, input_type="document")

    for number, (chunk, embedding) in enumerate(zip(chunks, chunk_embeddings), start=1):
        show(f"Chunk {number}", chunk, "green")
        show(
            f"Embedding {number} ({len(embedding)} numbers)",
            preview(embedding),
            "magenta",
        )

    question = "I'm curious about the company. In particular, what did the software engineering dept do this year?"
    question_embedding = embed([question], input_type="query")[0]

    show("Question", question, "cyan")
    show(
        f"Question embedding ({len(question_embedding)} numbers)",
        preview(question_embedding),
        "magenta",
    )

    results = []
    for chunk, embedding in zip(chunks, chunk_embeddings):
        similarity = cosine_similarity(question_embedding, embedding)
        results.append((similarity, chunk))

    results.sort(reverse=True)

    for position, (similarity, chunk) in enumerate(results, start=1):
        show(
            f"#{position} · similarity {similarity:.3f} · distance {1 - similarity:.3f}",
            chunk,
            "green" if position == 1 else "yellow",
        )


if __name__ == "__main__":
    main()
