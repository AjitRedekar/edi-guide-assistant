import numpy as np
from sentence_transformers import SentenceTransformer
from index import collection

MODEL = SentenceTransformer("all-MiniLM-L6-v2")


def top_k(question: str, passages: list[str], k: int = 3) -> list[tuple[float, str]]:

    passage_vectors = MODEL.encode(passages)
    question_vector = MODEL.encode(question)

    def cosine_similarity(a, b):
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    scores = [cosine_similarity(question_vector, v) for v in passage_vectors]

    return (sorted(zip(scores, passages), reverse=True))[:k]
