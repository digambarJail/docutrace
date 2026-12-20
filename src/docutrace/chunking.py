import re
from dataclasses import dataclass, asdict
from pathlib import Path

import tiktoken

@dataclass
class DocumentChunk:
    chunk_id       : str
    document_id    : str
    content        : str
    embedding_text : str
    heading_path   : list[str]
    chunk_index    : int
    source         : str
    token_count    : int

class MarkdownChunker:
    def __init__(self, max_tokens: int = 500):
        self.max_tokens = max_tokens
        self.encoder = tiktoken.get_encoding("cl100k_base")
        
    def count_tokens(self, text: str) -> int:
        return len(self.encoder.encode(text))
    
    def parse_sections(self, text: str):
        """Extract content blocks and their heading hierarchy."""
        heading_stack = []
        blocks = []
        current_lines = []
        in_code_block = False

        def flush():
            content = "\n".join(current_lines).strip()
            if content:
                blocks.append({
                    "content": content,
                    "heading_path": heading_stack.copy()
                })
            current_lines.clear()

        for line in text.splitlines():
            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                current_lines.append(line)
                continue
        
            if not in_code_block:
                match = re.match(r"^(#{1,6})\s+(.+)$", line)
                if match:
                    flush()
                    level = len(match.group(1))
                    heading = match.group(2).strip()

                    heading_stack[:] = heading_stack[:level - 1]
                    heading_stack.append(heading)
                    continue
            
                if not line.strip():
                    flush()
                    continue
            
            current_lines.append(line)
        flush()
        return blocks
    
    def split_oversized_block(self, text: str):
        """Split oversized blocks at sentence boundaries."""
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        pieces = []
        current = []

        for sentence in sentences:
            candidate = " ".join(current + [sentence])
            if current and self.count_tokens(candidate) > self.max_tokens:
                pieces.append(" ".join(current))
                current = [sentence]
            else:
                current.append(sentence)
            
            if self.count_tokens(" ".join(current)) > self.max_tokens:
                words = " ".join(current).split()
                current = []
                fragment = []

                for word in words:
                    candidate = " ".join(fragment + [word])
                    if fragment and self.count_tokens(candidate) > self.max_tokens:
                        pieces.append(" ".join(fragment))
                        fragment = [word]
                    else:
                        fragment.append(word)

                if fragment:
                    current = fragment
            
        if current:
            pieces.append(" ".join(current))

        return pieces

    def chunk(self, text: str, document_id: str, source: str):
        blocks = self.parse_sections(text)
        chunks = []
        current_content = []
        current_heading = []

        def flush():
            if not current_content:
                return

            content = "\n\n".join(current_content).strip()
            heading_path = current_heading.copy()

            heading_context = " > ".join(heading_path)
            embedding_text = (
                f"{heading_context}\n\n{content}"
                if heading_context else content
            )

            index = len(chunks)
            chunks.append(
                DocumentChunk(
                    chunk_id=f"{document_id}_chunk_{index:04d}",
                    document_id=document_id,
                    content=content,
                    embedding_text=embedding_text,
                    heading_path=heading_path,
                    chunk_index=index,
                    source=source,
                    token_count=self.count_tokens(embedding_text),
                )
            )

            current_content.clear()
        
        for block in blocks:
            content = block["content"]
            heading_path = block["heading_path"]

            if current_content and heading_path != current_heading:
                flush()
            
            current_heading = heading_path.copy()

            if self.count_tokens(content) > self.max_tokens:
                flush()
                pieces = self.split_oversized_block(content)

                for piece in pieces:
                    current_content.append(piece)
                    flush()
                
                continue

            candidate = "\n\n".join(current_content + [content])
            heading_context = " > ".join(heading_path)
            candidate_embedding = (
                f"{heading_context}\n\n{candidate}"
                if heading_context else candidate
            )
            if current_content and self.count_tokens(candidate_embedding) > self.max_tokens:
                flush()

            current_content.append(content)
        
        flush()
        return chunks