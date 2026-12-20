from pathlib import Path

import chromadb

from chunk import chunk_by_headings
from search import MODEL
from store import CHROMA_PATH, COLLECTION


def build_index(collection, guide_text: str) -> int:
    """Embed the guide's chunks and store them; return the number of chunks."""
    chunks = chunk_by_headings(guide_text)
    collection.upsert(
        ids=[c.section for c in chunks],
        documents=[c.text for c in chunks],
        embeddings=MODEL.encode([c.text for c in chunks]).tolist(),
        metadatas=[
            {"section": c.section, "partner": "Tamberline", "guide_version": "3.2"}
            for c in chunks
        ],
    )
    return len(chunks)


if __name__ == "__main__":
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(
        name=COLLECTION, configuration={"hnsw": {"space": "cosine"}}
    )
    guide = Path("docs/tamberline_850_guide.md").read_text(encoding="utf-8")
    count = build_index(collection, guide)
    print(f"Indexed {count} chunks; collection now holds {collection.count()}.")
