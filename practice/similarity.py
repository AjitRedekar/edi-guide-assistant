import numpy as np
from sentence_transformers import SentenceTransformer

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
    model = SentenceTransformer("all-MiniLM-L6-v2")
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


def keyword_search(questions: list, passages: list):
    for question in questions:
        print(f"{question} ")
        for keyword in question.split():
            for passage in passages:
                keyword_match_count = 0
                passage = passage.lower()
                if keyword.lower() in passage.split():
                    keyword_match_count += 1

                (
                    print(f"{keyword_match_count} / {len(question.split())} {passage}")
                    if keyword_match_count > 0
                    else None
                )


print("using Sentence Transformer:")
SentenceTransformer_search(questions, passages)
print("using keyword search:")
keyword_search(questions, passages)
