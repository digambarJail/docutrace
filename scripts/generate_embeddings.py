
import argparse
import json

from pathlib import Path

from docutrace.embeddings import (
    LocalEmbeddingProvider,
    embed_chunks,
)


def read_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON at {path}:{line_number}"
                ) from exc


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("corpus/chunks.jsonl"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("corpus/embedded_chunks.jsonl"),
    )
    parser.add_argument(
        "--model",
        default="BAAI/bge-small-en-v1.5",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=64,
    )

    args = parser.parse_args()

    if not args.input.exists():
        raise FileNotFoundError(args.input)

    print(f"Loading embedding model: {args.model}")

    provider = LocalEmbeddingProvider(args.model)

    print(f"Embedding dimensions: {provider.dimensions}")

    args.output.parent.mkdir(parents=True, exist_ok=True)

    temp_output = args.output.with_name(args.output.name + ".tmp")
    count = 0

    try:
        with temp_output.open("w", encoding="utf-8") as file:
            chunks = read_jsonl(args.input)

            for embedded_chunk in embed_chunks(
                chunks,
                provider,
                batch_size=args.batch_size,
            ):
                file.write(
                    json.dumps(embedded_chunk, ensure_ascii=False) + "\n"
                )
                count += 1
                print(f"Embedded {count} chunks", end="\r")

        if count == 0:
            raise ValueError("No chunks found in input file")

        temp_output.replace(args.output)

    except Exception:
        temp_output.unlink(missing_ok=True)
        raise

    print(f"\nGenerated embeddings for {count} chunks.")
    print(f"Model: {provider.model_id}")
    print(f"Dimensions: {provider.dimensions}")
    print(f"Saved to: {args.output}")


if __name__ == "__main__":
    main()
