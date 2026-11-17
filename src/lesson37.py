import math
import re
from collections import Counter
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty

console = Console()

REPORT_PATH = Path(__file__).resolve().parent.parent / "data" / "report.md"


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


def tokenize(text):
    return re.findall(r"[\w-]+", text.lower())


class BM25Index:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.documents = []
        self.term_counts = []  # quantas vezes cada termo aparece em cada documento
        self.document_frequency = Counter()  # em quantos documentos cada termo aparece

    def add_document(self, document):
        terms = tokenize(document["content"])
        counts = Counter(terms)

        self.documents.append(document)
        self.term_counts.append(counts)
        self.document_frequency.update(counts.keys())

    def idf(self, term):
        total = len(self.documents)
        containing = self.document_frequency[term]
        return math.log((total - containing + 0.5) / (containing + 0.5) + 1)

    def search(self, query, k=3):
        query_terms = tokenize(query)
        average_length = sum(sum(c.values()) for c in self.term_counts) / len(
            self.documents
        )

        results = []
        for document, counts in zip(self.documents, self.term_counts):
            length = sum(counts.values())
            score = 0.0
            for term in query_terms:
                frequency = counts[term]
                if frequency == 0:
                    continue
                normalization = self.k1 * (
                    1 - self.b + self.b * length / average_length
                )
                score += (
                    self.idf(term)
                    * frequency
                    * (self.k1 + 1)
                    / (frequency + normalization)
                )
            results.append((document, score))

        results.sort(key=lambda result: result[1], reverse=True)

        return results[:k]


def main() -> None:
    text = REPORT_PATH.read_text()
    chunks = chunk_by_section(text)

    store = BM25Index()
    for chunk in chunks:
        store.add_document({"content": chunk})

    query = "What happened with INC-2023-Q4-011?"
    results = store.search(query, 3)

    show("Query", query, "cyan")
    for position, (doc, score) in enumerate(results, start=1):
        show(
            f"#{position} · score {score:.3f}",
            doc["content"][:200],
            "green" if position == 1 else "yellow",
        )


if __name__ == "__main__":
    main()
