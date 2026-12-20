# DocuTrace starter corpus

This is a small, original synthetic technical corpus created to help you implement
DocuTrace. It is not copied from official framework documentation and is not a
production benchmark.

Contents:
- `documents/`: five short Markdown documents
- `evaluation_questions.jsonl`: 20 starter questions with expected answers,
  answerability, and source document labels

Use it to test file ingestion, chunking, indexing, retrieval, citations, and
abstention. Treat the question labels as document-level ground truth initially.
Once your chunking pipeline runs, add the actual retrieved chunk IDs or passage
spans to a separate evaluation record.

Suggested first milestone:
1. Ingest the five Markdown files.
2. Split them into chunks and retain document + chunk metadata.
3. Run the 20 questions through retrieval.
4. Inspect whether the expected source document appears in top-k.
5. Implement answer generation and citations only after retrieval works.
