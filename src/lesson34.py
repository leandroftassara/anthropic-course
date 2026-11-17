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

DOCUMENT = """# Annual Report 2050

## Medical Research
This year our lab studied a new bug that spreads through mosquitoes. The team ran three clinical trials! Results were promising. Two vaccines are now in the final phase. We expect approval next year.

## Software Engineering
Our engineers fixed 1,240 bugs this year. Most of them were found by automated tests. The release cycle dropped from six weeks to two. Did the new CI pipeline help? Yes, it cut build times in half.

## Financial Overview
Revenue grew 18% compared to last year. Operating costs stayed flat. The board approved a new budget for research and hiring."""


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


# Recebe uma lista de textos e gera todos os embeddings numa única requisição,
# para não estourar o limite de 3 requisições por minuto do plano sem pagamento.
def generate_embeddings(texts, model="voyage-3-large", input_type="query"):
    result = CLIENT.embed(texts, model=model, input_type=input_type)
    return result.embeddings


def preview(embedding, size=10):
    numbers = ", ".join(str(number) for number in embedding[:size])
    return f"[{numbers}, ...]"


def main() -> None:
    chunks = chunk_by_section(DOCUMENT)
    embeddings = generate_embeddings(chunks, input_type="document")

    for number, (chunk, embedding) in enumerate(zip(chunks, embeddings), start=1):
        show(f"Chunk {number}", chunk, "green")
        show(
            f"Embedding {number} ({len(embedding)} numbers)",
            preview(embedding),
            "magenta",
        )


if __name__ == "__main__":
    main()
