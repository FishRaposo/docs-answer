"""Deterministic chunking: split markdown on headings, then pack paragraphs
to ~target tokens (whitespace-split estimate). Every chunk carries its source
path, heading trail and ordinal so citations resolve to a real place."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_TOKEN = re.compile(r"\S+")
_CODE_BLOCK = re.compile(r"```.*?```", re.S)
_INCLUDE = re.compile(r"\{\*.*?\*\}")  # FastAPI docs include markers
_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


@dataclass
class Chunk:
    source_path: str
    heading: str
    ordinal: int
    text: str

    @property
    def token_count(self) -> int:
        return len(_TOKEN.findall(self.text))


def _strip(text: str) -> str:
    text = _CODE_BLOCK.sub(" ", text)
    text = _INCLUDE.sub(" ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)  # images
    text = re.sub(r"<img[^>]*>", " ", text)  # html img tags
    text = re.sub(r"<[^>]+>", " ", text)  # residual html
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # links -> label
    text = re.sub(r"\{\s*#[^}]*\}", " ", text)  # mkdocs heading anchors { #slug }
    text = re.sub(r"(?m)^\s*///.*$", " ", text)  # mkdocs admonition fences
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)  # bold
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"\1", text)  # italic
    text = re.sub(r"`([^`]+)`", r"\1", text)  # code spans
    return re.sub(r"\s+", " ", text).strip()


def chunk_markdown(text: str, source_path: str, target_tokens: int = 220) -> list[Chunk]:
    chunks: list[Chunk] = []
    heading = "(untitled)"
    buf: list[str] = []
    ordinal = 0

    def flush() -> None:
        nonlocal ordinal
        body = _strip(" ".join(buf))
        buf.clear()
        if len(body) < 40:
            return
        words = body.split()
        step = max(1, target_tokens)
        for i in range(0, len(words), step):
            piece = " ".join(words[i : i + step])
            if len(piece) >= 40:
                chunks.append(Chunk(source_path, heading, ordinal, piece))
                ordinal += 1

    for line in text.splitlines():
        m = _HEADING.match(line)
        if m:
            flush()
            heading = _strip(m.group(2)) or heading
            continue
        if line.strip() == "":
            flush()
        else:
            buf.append(line)
    flush()
    return chunks


def chunk_corpus(root: Path) -> list[Chunk]:
    out: list[Chunk] = []
    for md in sorted(root.rglob("*.md")):
        if md.name in ("MANIFEST.md", "README.md") or md.name.startswith("LICENSE"):
            continue
        rel = md.relative_to(root).as_posix()
        out.extend(chunk_markdown(md.read_text(encoding="utf-8"), rel))
    return out
