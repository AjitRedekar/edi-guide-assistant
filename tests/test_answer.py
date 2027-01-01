import anthropic
import httpx2
import pytest

import answer
from answer import GuideAnswer, answer_question, build_prompt

SECTIONS = [
    (
        0.62,
        "4. Acknowledgment requirements",
        "4. Acknowledgment requirements\n\n855 within 24 hours.",
    ),
    (
        0.44,
        "2. Supplier onboarding and testing",
        "2. Supplier onboarding and testing\n\nTesting details.",
    ),
    (0.39, "7.3 DTM – Dates", "7.3 DTM – Dates\n\nShip window dates."),
]

QUESTION = "How long do I have to send the 855?"


class FakeParsedResponse:
    """Stands in for the response from claude.messages.parse."""

    def __init__(self, parsed_output, stop_reason="end_turn"):
        self.parsed_output = parsed_output
        self.stop_reason = stop_reason


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    """Every test: an API key is set, and retrieval returns SECTIONS."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(answer, "ask", lambda collection, question: SECTIONS)


def fake_parse_returning(result):
    sent = {}

    def fake_parse(**kwargs):
        sent.update(kwargs)
        return FakeParsedResponse(result)

    return fake_parse, sent


def test_prompt_contains_question_and_every_section():
    prompt = build_prompt(QUESTION, SECTIONS)
    assert f"<question>{QUESTION}</question>" in prompt
    for _, heading, text in SECTIONS:
        assert f'<section heading="{heading}">' in prompt
        assert text in prompt


def test_covered_answer_is_returned(monkeypatch):
    expected = GuideAnswer(
        covered=True,
        answer="Within 24 hours of receipt.",
        sources=["4. Acknowledgment requirements"],
    )
    fake_parse, sent = fake_parse_returning(expected)
    monkeypatch.setattr(answer.claude.messages, "parse", fake_parse)

    assert answer_question(None, QUESTION) == expected
    assert QUESTION in sent["messages"][0]["content"]
    assert sent["output_format"] is GuideAnswer


def test_not_covered_answer_is_returned(monkeypatch):
    expected = GuideAnswer(
        covered=False, answer="The retrieved sections do not answer it.", sources=[]
    )
    fake_parse, _ = fake_parse_returning(expected)
    monkeypatch.setattr(answer.claude.messages, "parse", fake_parse)

    result = answer_question(None, "What are the payment terms?")
    assert result is not None
    assert result.covered is False
    assert result.sources == []


def test_invented_citation_is_rejected(monkeypatch, capsys):
    invented = GuideAnswer(
        covered=True,
        answer="Within 24 hours.",
        sources=["4. Acknowledgment requirements", "12. Compliance charges"],
    )
    fake_parse, _ = fake_parse_returning(invented)
    monkeypatch.setattr(answer.claude.messages, "parse", fake_parse)

    assert answer_question(None, QUESTION) is None
    assert "12. Compliance charges" in capsys.readouterr().out


def test_api_error_returns_none(monkeypatch):
    def fake_parse(**kwargs):
        request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
        raise anthropic.APIConnectionError(request=request)

    monkeypatch.setattr(answer.claude.messages, "parse", fake_parse)
    assert answer_question(None, QUESTION) is None


def test_missing_key_returns_none_without_calling_api(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY")

    def must_not_be_called(**kwargs):
        raise AssertionError("the API was called without a key")

    monkeypatch.setattr(answer.claude.messages, "parse", must_not_be_called)
    assert answer_question(None, QUESTION) is None


def test_no_structured_result_returns_none(monkeypatch):
    fake_parse, _ = fake_parse_returning(None)
    monkeypatch.setattr(answer.claude.messages, "parse", fake_parse)
    assert answer_question(None, QUESTION) is None
