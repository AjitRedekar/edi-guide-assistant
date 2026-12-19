from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class Chunk:
    section: str
    lines: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return f"{self.section}\n\n" + "\n".join(self.lines).strip()

    def has_body(self) -> bool:
        return any(line.strip() for line in self.lines)


def chunk_by_headings(text: str) -> list[Chunk]:
    """Split a markdown guide at ## and ### headings; skip sections with no body."""
    chunks: list[Chunk] = []
    current: Chunk | None = None

    for line in text.splitlines():
        if line.startswith(("# ", "## ", "### ")):
            if current is not None and current.has_body():
                chunks.append(current)
            current = Chunk(section=line.lstrip("#").strip())
        elif current is not None:
            current.lines.append(line)

    if current is not None and current.has_body():
        chunks.append(current)
    return chunks


if __name__ == "__main__":
    guide = Path("docs/tamberline_850_guide.md").read_text(encoding="utf-8")
    for chunk in chunk_by_headings(guide):
        print(chunk.section, len(chunk.text))
