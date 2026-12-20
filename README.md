## Initial Design Decisions

### 1. Document Processing

- Input format: Markdown (`.md`) initially.
- Each document is processed independently.
- Documents retain a stable document ID and source filename.

### 2. Chunking Strategy

- Use **structure-aware chunking** as the primary strategy.
- Parse Markdown headings and preserve the complete heading hierarchy.
- Pack consecutive paragraphs into chunks until the configured token limit is reached.
- Maximum chunk size: 500 tokens (configurable).
- Split oversized sections at paragraph boundaries.
- Split oversized paragraphs at sentence boundaries, with fixed-size splitting as a last resort.
- No chunk overlap initially; evaluate it later.

### 3. Embedding Preparation

- Include heading hierarchy along with chunk content when generating embeddings.
- Keep original chunk content separate from embedding text.
- Use token-based size measurement rather than character-based measurement.

### 4. Chunk Metadata

Each chunk stores:

- `chunk_id`
- `document_id`
- `content`
- `embedding_text`
- `heading_path`
- `chunk_index`
- `source`
- `token_count`

### 5. Initial Scope

- Implement chunking independently of the embedding provider.
- Use `tiktoken` with `cl100k_base` for initial token counting.
- Store generated chunks as JSONL initially.
- Add automated tests before proceeding to embedding generation.

### 6. Future Experiments

- Fixed-size vs. structure-aware chunking.
- Different chunk sizes.
- Overlap vs. no overlap.
- Retrieval quality across chunking configurations.
