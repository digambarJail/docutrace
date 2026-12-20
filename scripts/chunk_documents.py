
import json
from pathlib import Path
from dataclasses import asdict

from docutrace.chunking import MarkdownChunker

CORPUS_DIR = Path("docutrace_starter_corpus/documents")
OUTPUT_FILE = Path("corpus/chunks.jsonl")


def main():
    chunker = MarkdownChunker(max_tokens=500)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as output:
        for file_path in sorted(CORPUS_DIR.glob("*.md")):
            text = file_path.read_text(encoding="utf-8")

            document_id = file_path.stem

            chunks = chunker.chunk(
                text=text,
                document_id=document_id,
                source=file_path.name,
            )

            for chunk in chunks:
                output.write(
                    json.dumps(asdict(chunk), ensure_ascii=False) + "\n"
                )

            print(f"{file_path.name}: {len(chunks)} chunks")

    print(f"Saved chunks to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
