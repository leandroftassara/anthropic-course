import re

from rich.console import Console
from rich.panel import Panel

console = Console()

DOCUMENT = """# Annual Report 2050

## Medical Research
This year our lab studied a new bug that spreads through mosquitoes. The team ran three clinical trials! Results were promising. Two vaccines are now in the final phase. We expect approval next year.

## Software Engineering
Our engineers fixed 1,240 bugs this year. Most of them were found by automated tests. The release cycle dropped from six weeks to two. Did the new CI pipeline help? Yes, it cut build times in half.

## Financial Overview
Revenue grew 18% compared to last year. Operating costs stayed flat. The board approved a new budget for research and hiring."""


def show_chunks(title, chunks, color):
    console.print(f"\n[bold {color}]{title} — {len(chunks)} chunks[/]")
    for number, chunk in enumerate(chunks, start=1):
        console.print(
            Panel(
                chunk, title=f"Chunk {number}", title_align="left", border_style=color
            )
        )


def chunk_by_char(text, chunk_size=150, chunk_overlap=20):
    chunks = []
    start_idx = 0

    while start_idx < len(text):
        end_idx = min(start_idx + chunk_size, len(text))
        chunk_text = text[start_idx:end_idx]
        chunks.append(chunk_text)

        start_idx = end_idx - chunk_overlap if end_idx < len(text) else len(text)

    return chunks


def chunk_by_section(document_text):
    pattern = r"\n## "
    return re.split(pattern, document_text)


def chunk_by_sentence(text, max_sentences_per_chunk=5, overlap_sentences=1):
    sentences = re.split(r"(?<=[.!?])\s+", text)

    chunks = []
    start_idx = 0

    while start_idx < len(sentences):
        end_idx = min(start_idx + max_sentences_per_chunk, len(sentences))
        current_chunk = sentences[start_idx:end_idx]
        chunks.append(" ".join(current_chunk))

        start_idx += max_sentences_per_chunk - overlap_sentences

        start_idx = max(start_idx, 0)

    return chunks


def main() -> None:
    show_chunks("Size-based (chunk_by_char)", chunk_by_char(DOCUMENT), "cyan")
    show_chunks(
        "Structure-based (chunk_by_section)", chunk_by_section(DOCUMENT), "green"
    )
    show_chunks(
        "Sentence-based (chunk_by_sentence)", chunk_by_sentence(DOCUMENT), "magenta"
    )


if __name__ == "__main__":
    main()
