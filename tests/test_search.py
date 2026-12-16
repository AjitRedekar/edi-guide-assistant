import pytest

from search import top_k

PASSAGES = [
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

QUESTIONS = [
    "how do I know an order is replacing an earlier one?",
    "where will warehouse address go?",
    "how soon order shall be confirmed?",
    "where to find Po line details?",
    "where to find GST number?",
]


@pytest.mark.parametrize(
    "question, expected",
    [
        ("how do I know an order is replacing an earlier one?", 1),
        ("how soon order shall be confirmed?", 8),
        ("where to find Po line details?", 5),
    ],
)
def test_best_passage(question, expected):
    assert top_k(question, PASSAGES)[0][1] == PASSAGES[expected]
