# Document Retrieval Basics

A retrieval-augmented generation system first searches a knowledge collection
for passages relevant to a user question, then supplies selected passages
to a language model to help it answer.

Chunking divides long documents into smaller passages. Very small chunks may
lose context; very large chunks may contain irrelevant material and consume
more context-window space. Chunk size and overlap should be chosen and
evaluated for the target documents and questions.

Dense retrieval represents text with embedding vectors and compares vectors
to find semantically related passages. Keyword retrieval uses lexical matches
and can be strong for exact names, identifiers, and technical terms.

Hybrid retrieval combines different retrieval signals. Reciprocal Rank Fusion
(RRF) combines ranked result lists using rank positions rather than requiring
the raw scores from different retrieval systems to be directly comparable.

Retrieval quality and answer quality are related but distinct. A system may
retrieve the correct passage yet generate an unsupported answer. Evaluation
should therefore inspect both the evidence retrieved and the final response.
