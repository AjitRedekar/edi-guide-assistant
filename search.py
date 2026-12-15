import numpy as np
from sentence_transformers import SentenceTransformer


def top_k(question: str, passages: list, k=3) -> list[tuple[float, str]]:
    model = SentenceTransformer("all-MiniLM-L6-v2")
    passage_vectors = model.encode(passages)
    question_vector = model.encode(question)

    def cosine_similarity(a, b):
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    scores = [cosine_similarity(question_vector, v) for v in passage_vectors]

    return (sorted(zip(scores, passages), reverse=True))[:k]
