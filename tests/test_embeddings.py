
import pytest

from docutrace.embeddings import embed_chunks


class FakeEmbeddingProvider:
    model_id = "fake-model"
    dimensions = 3

    def __init__(self):
        self.calls = []

    def embed(self, texts):
        self.calls.append(texts)

        return [
            [0.1, 0.2, 0.3]
            for _ in texts
        ]


def test_chunks_are_embedded_in_batches():
    provider = FakeEmbeddingProvider()

    chunks = [
        {"chunk_id": str(i), "embedding_text": f"Text {i}"}
        for i in range(5)
    ]

    result = list(embed_chunks(chunks, provider, batch_size=2))

    assert len(result) == 5
    assert [len(call) for call in provider.calls] == [2, 2, 1]


def test_original_metadata_is_preserved():
    provider = FakeEmbeddingProvider()

    chunk = {
        "chunk_id": "abc",
        "content": "Original content",
        "embedding_text": "Heading > Original content",
        "heading_path": ["Heading"],
    }

    result = list(embed_chunks([chunk], provider))

    assert result[0]["content"] == chunk["content"]
    assert result[0]["heading_path"] == chunk["heading_path"]
    assert result[0]["embedding_model"] == "fake-model"
    assert result[0]["embedding_dimensions"] == 3
    assert len(result[0]["embedding"]) == 3


def test_empty_embedding_text_is_rejected():
    provider = FakeEmbeddingProvider()

    chunks = [{"chunk_id": "abc", "embedding_text": " "}]

    with pytest.raises(ValueError):
        list(embed_chunks(chunks, provider))


def test_mismatched_embedding_count_is_rejected():
    class BrokenProvider:
        model_id = "broken"
        dimensions = 3

        def embed(self, texts):
            return []

    chunks = [{"chunk_id": "abc", "embedding_text": "Some text"}]

    with pytest.raises(RuntimeError):
        list(embed_chunks(chunks, BrokenProvider()))


def test_invalid_batch_size_is_rejected():
    provider = FakeEmbeddingProvider()

    with pytest.raises(ValueError):
        list(embed_chunks([], provider, batch_size=0))
