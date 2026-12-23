import sys
from dotenv import load_dotenv

import chromadb
from chromadb.errors import NotFoundError

from search import MODEL
from store import CHROMA_PATH, COLLECTION

load_dotenv()


def ask(collection, question: str, k: int = 3) -> list[tuple[float, str, str]]:
    """Return (similarity, section, text) for the k chunks nearest to the question."""
    result = collection.query(
        query_embeddings=MODEL.encode([question]).tolist(),
        n_results=k,
    )
    return [
        (1 - distance, meta["section"], doc)
        for distance, meta, doc in zip(
            result["distances"][0], result["metadatas"][0], result["documents"][0]
        )
    ]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print('Usage: python ask.py "your question"')
        raise SystemExit(1)

    client = chromadb.PersistentClient(path=CHROMA_PATH)
    try:
        collection = client.get_collection(COLLECTION)
    except NotFoundError:
        print("No index found. Run python index.py first.")
        raise SystemExit(1)

    for similarity, section, _ in ask(collection, sys.argv[1]):
        print(f"{similarity:.3f}  {section}")
