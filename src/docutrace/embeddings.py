
from typing import Iterable, Protocol

from sentence_transformers import SentenceTransformer


class EmbeddingProvider(Protocol):
    model: str
    dimensions: int

    def embed(self, texts: list[str]) -> list[list[float]]:
        ...


class LocalEmbeddingProvider:
    """Generate embeddings using a locally running SentenceTransformer."""

    def __init__(
        self,
        model_name: str = "BAAI/bge-small-en-v1.5",
    ):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

        self.dimensions = 384
        self.max_seq_length = self.model.max_seq_length

    @property
    def model_id(self) -> str:
        return self.model_name

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        # Prevent silent truncation by the model tokenizer.
        for index, text in enumerate(texts):
            tokens = self.model.tokenizer(
                text,
                add_special_tokens=True,
                truncation=False,
            )["input_ids"]

            if len(tokens) > self.max_seq_length:
                raise ValueError(
                    f"Input {index} has {len(tokens)} model tokens, "
                    f"but the model supports at most {self.max_seq_length}. "
                    "Reduce the chunk size before generating embeddings."
                )

        vectors = self.model.encode(
            texts,
            batch_size=len(texts),
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        result = vectors.tolist()

        if len(result) != len(texts):
            raise RuntimeError("Embedding count does not match input count")

        if any(len(vector) != self.dimensions for vector in result):
            raise RuntimeError("Unexpected embedding dimensions")

        return result
    
    def embed_query(self, query: str) -> list[float]:
        """Generate an embedding for a search query using BGE's query instruction."""
        if not query.strip():
            raise ValueError("Query cannot be empty")
        
        prefixed_query = (
            "Represent this sentence for searching relevant passages: "
            + query
        )

        return self.embed([prefixed_query])[0]


def embed_chunks(
    chunks: Iterable[dict],
    provider: EmbeddingProvider,
    batch_size: int = 64,
):
    """Generate embeddings while preserving original chunk metadata."""

    if batch_size <= 0:
        raise ValueError("batch_size must be positive")

    batch = []

    def process_batch(items):
        texts = [item["embedding_text"] for item in items]
        vectors = provider.embed(texts)

        if len(vectors) != len(items):
            raise RuntimeError(
                "Embedding count does not match chunk count"
            )

        for chunk, vector in zip(items, vectors):
            yield {
                **chunk,
                "embedding": vector,
                "embedding_model": provider.model_id,
                "embedding_dimensions": len(vector),
            }

    for chunk in chunks:
        embedding_text = chunk.get("embedding_text")

        if not isinstance(embedding_text, str) or not embedding_text.strip():
            raise ValueError(
                f"Missing or empty embedding_text: "
                f"{chunk.get('chunk_id', 'unknown')}"
            )

        batch.append(chunk)

        if len(batch) >= batch_size:
            yield from process_batch(batch)
            batch = []

    if batch:
        yield from process_batch(batch)
