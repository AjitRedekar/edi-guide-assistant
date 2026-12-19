from pathlib import Path

from chunk import chunk_by_headings

GUIDE = (Path(__file__).parent.parent / "docs" / "tamberline_850_guide.md").read_text(
    encoding="utf-8"
)


def test_guide_has_19_chunks():
    assert len(chunk_by_headings(GUIDE)) == 20


def test_each_chunk_starts_with_its_heading():
    for chunk in chunk_by_headings(GUIDE):
        assert chunk.text.startswith(chunk.section)
        assert not chunk.section.startswith("#")


def test_heading_only_sections_are_skipped():
    text = "## 7. Header segments\n\n### 7.1 BEG\n\nBEG details"
    chunks = chunk_by_headings(text)
    assert [c.section for c in chunks] == ["7.1 BEG"]
