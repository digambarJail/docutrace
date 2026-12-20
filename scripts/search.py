import argparse
import os

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from pgvector import Vector

from docutrace.embeddings import LocalEmbeddingProvider

def search(
    query: str,
    provider: LocalEmbeddingProvider,
    database_url: str,
    top_k: int = 3,
):
    query_vector = provider.embed_query(query)

    with psycopg.connect(database_url) as conn:
        register_vector(conn)
        results = conn.execute(
            """
            SELECT
                c.chunk_id,
                d.source,            
                c.heading_path,
                c.content,
                c.embedding <=> %s AS cosine_distance
            FROM chunks AS c
            JOIN documents AS d
                ON d.document_id = c.document_id
            ORDER BY c.embedding <=> %s
            LIMIT %s
""",
            (Vector(query_vector), Vector(query_vector), top_k),   
        ).fetchall()
    
    return results

def main():
    parser = argparse.ArgumentParser(description="Search DocuTrace using semantic similarity")

    parser.add_argument("query", help="Question to search for")
    parser.add_argument("--top-k", type=int, default=3)

    args = parser.parse_args()

    if args.top_k <= 0:
        parser.error("--top-k must be greater than zero")
    
    load_dotenv()

    database_url = os.getenv("DOCUTRACE_DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DOCUTRACE_DATABASE_URL is not configured"
        )

    provider = LocalEmbeddingProvider()

    results = search(
        args.query,
        provider,
        database_url,
        args.top_k
    )

    print(f"\nQuery: {args.query}")
    print(f"Results found: {len(results)}")

    for rank, result in enumerate(results, start=1):
        chunk_id, source, heading_path, content, distance = result

        print("\n" + "=" * 70)
        print(f"Rank: {rank}")
        print(f"Chunk: {chunk_id}")
        print(f"Source: {source}")
        print(f"Heading: {' > '.join(heading_path)}")
        print(f"Cosine distance: {distance:.4f}")
        print("-" * 70)
        print(content)

if __name__ == "__main__":
    main()