import re
import numpy as np

from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

passages = [
    "BEG01 code 00 indicates an original purchase order.",
    "BEG01 code 05 indicates the order replaces a previously sent order.",
    "BEG01 code 01 indicates the order is cancelled.",
    "The N1 segment with qualifier ST identifies the ship-to location.",
    "The N1 segment with qualifier BT identifies the bill-to party.",
    "PO1 contains the quantity, unit of measure and unit price for each line.",
    "The CTT segment carries the total number of PO1 line items.",
    "Requested ship date is sent in DTM with qualifier 002.",
    "Orders must be acknowledged with an 855 within 24 hours.",
    "Unit of measure CA means case; EA means each.",
]

questions = [
    "how do I know an order is replacing an earlier one?",
    "where will warehouse address go?",
    "how soon order shall be confirmed?",
    "where to find Po line details?",
    "where to find GST number?",
]


def SentenceTransformer_search(questions: list, passages: list):

    for question in questions:
        passage_vectors = model.encode(passages)  # one vector per passage
        question_vector = model.encode(question)

        print(f"question: {question}")
        print("answers with rank as below:")

        def cosine_similarity(a, b):
            return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

        scores = [cosine_similarity(question_vector, v) for v in passage_vectors]

        for score, passage in (sorted(zip(scores, passages), reverse=True))[:3]:
            print(f"    {score:.3f}   {passage}")


def print_keyword_search(questions: list, passages: list):
    def words(text: str) -> set[str]:
        return set(re.findall(r"[a-z0-9]+", text.lower()))

    def keyword_search(
        question: str, passages: list[str], k: int = 3
    ) -> list[tuple[int, str]]:
        q = words(question)
        scored = [(len(q & words(p)), p) for p in passages]
        return sorted(scored, reverse=True)[:k]

    for question in questions:
        print(question)
        print(f"    {keyword_search(question, passages, 3)}")


print("using Sentence Transformer:")
SentenceTransformer_search(questions, passages)
print("using keyword search:")
print_keyword_search(questions, passages)
