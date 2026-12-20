import chromadb
from pathlib import Path

from search import MODEL
from chunk import chunk_by_headings

client = chromadb.PersistentClient(path="chroma")
collection = client.get_or_create_collection(
    name="tamberline_850",
    configuration={"hnsw": {"space": "cosine"}},
)

guide = Path("docs/tamberline_850_guide.md").read_text(encoding="utf-8")
for chunk in chunk_by_headings(guide):
    collection.upsert(
        ids=[chunk.section],  # one unique id per chunk, e.g. the section heading
        documents=[chunk.text],  # the chunk texts
        embeddings=MODEL.encode([chunk.text]).tolist(),
        metadatas=[
            {"section": chunk.section, "partner": "Tamberline", "guide_version": "3.2"}
        ],
    )
