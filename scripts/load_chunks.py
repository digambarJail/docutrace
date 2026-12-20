
import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector


INPUT_FILE = Path("corpus/embedded_chunks.jsonl")
EXPECTED_DIMENSIONS = 384


def read_chunks(path: Path) -> list[dict]:
    chunks = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                chunk = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON at line {line_number}"
                ) from exc

            required_fields = [
                "chunk_id",
                "document_id",
                "source",
                "content",
                "embedding_text",
                "heading_path",
                "chunk_index",
                "token_count",
                "embedding",
                "embedding_model",
                "embedding_dimensions",
            ]

            for field in required_fields:
                if field not in chunk:
                    raise ValueError(
                        f"Missing field '{field}' at line {line_number}"
                    )

            if len(chunk["embedding"]) != EXPECTED_DIMENSIONS:
                raise ValueError(
                    f"Invalid embedding dimensions in {chunk['chunk_id']}"
                )

            if chunk["embedding_dimensions"] != EXPECTED_DIMENSIONS:
                raise ValueError(
                    f"Invalid embedding metadata in {chunk['chunk_id']}"
                )

            chunks.append(chunk)

    if not chunks:
        raise ValueError("No chunks found")

    return chunks


def load_chunks(chunks: list[dict], database_url: str):
    document_ids = list({
        chunk["document_id"] for chunk in chunks
    })

    # All chunks in this initial ingestion must use the same model.
    models = {chunk["embedding_model"] for chunk in chunks}

    if len(models) != 1:
        raise ValueError("Chunks contain multiple embedding models")

    with psycopg.connect(database_url) as conn:
        register_vector(conn)

        # The connection context commits on success and rolls back on error.
        with conn.transaction():
            # Insert or update document records.
            documents = {}

            for chunk in chunks:
                documents[chunk["document_id"]] = chunk["source"]

            conn.cursor().executemany(
                """
                INSERT INTO documents (document_id, source, status)
                VALUES (%s, %s, 'ready')
                ON CONFLICT (document_id)
                DO UPDATE SET
                    source = EXCLUDED.source,
                    status = 'ready'
                """,
                [
                    (document_id, source)
                    for document_id, source in documents.items()
                ],
            )

            # Remove old chunks for these documents.
            # This prevents stale chunks after re-chunking.
            conn.execute(
                """
                DELETE FROM chunks
                WHERE document_id = ANY(%s)
                """,
                (document_ids,),
            )

            # Insert the current chunks.
            conn.cursor().executemany(
                """
                INSERT INTO chunks (
                    chunk_id,
                    document_id,
                    content,
                    embedding_text,
                    heading_path,
                    chunk_index,
                    token_count,
                    embedding,
                    embedding_model,
                    embedding_dimensions
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                )
                """,
                [
                    (
                        chunk["chunk_id"],
                        chunk["document_id"],
                        chunk["content"],
                        chunk["embedding_text"],
                        chunk["heading_path"],
                        chunk["chunk_index"],
                        chunk["token_count"],
                        chunk["embedding"],
                        chunk["embedding_model"],
                        chunk["embedding_dimensions"],
                    )
                    for chunk in chunks
                ],
            )

    print(f"Successfully loaded {len(chunks)} chunks.")
    print(f"Documents: {len(document_ids)}")
    print(f"Embedding model: {next(iter(models))}")


def main():
    load_dotenv()

    database_url = os.getenv("DOCUTRACE_DATABASE_URL")

    if not database_url:
        raise RuntimeError("DOCUTRACE_DATABASE_URL is not configured")

    chunks = read_chunks(INPUT_FILE)
    load_chunks(chunks, database_url)


if __name__ == "__main__":
    main()
