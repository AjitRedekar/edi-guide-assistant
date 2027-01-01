import sys
import os
import anthropic

import chromadb
from chromadb.errors import NotFoundError

from pydantic import BaseModel, Field


from store import CHROMA_PATH, COLLECTION
from ask import ask


class GuideAnswer(BaseModel):
    covered: bool = Field(
        description="True only if the provided sections answer the question"
    )
    answer: str = Field(
        description="The answer, or a short statement that the guide does not cover it"
    )
    sources: list[str] = Field(
        description="Headings of the sections the answer is based on; empty if not covered"
    )


SYSTEM_PROMPT = """You answer questions about a trading partner's EDI implementation guide.

Use only the guide sections provided. Do not use general knowledge of X12 or of
other trading partners: this partner's rules may differ from the standard.

If the sections answer the question, give a short, direct answer and list the
headings of the sections you used. If they do not, set covered to false and say
that the guide does not cover it. Never guess."""

claude = anthropic.Anthropic()  # read Anthropic api key


def build_prompt(question: str, sections: list[tuple[float, str, str]]) -> str:
    blocks = "\n\n".join(
        f'<section heading="{heading}">\n{text}\n</section>'
        for _, heading, text in sections
    )
    return f"{blocks}\n\n<question>{question}</question>"


def answer_question(collection, question) -> GuideAnswer | None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY not set; cannot answer from the guide.")
        return None

    sections = ask(collection, question)

    try:
        response = claude.messages.parse(
            model="claude-haiku-5-5",
            max_tokens=2000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_prompt(question, sections)}],
            output_format=GuideAnswer,
        )
    except anthropic.APIError as e:
        print(f"Guide Answer unavailable: {e}")
        return None

    if response.stop_reason == "max_tokens":
        print("Warning: response was cut off by max_tokens")

    answer = response.parsed_output
    if answer is None:
        print("answer unavailable: no structured result returned")
    else:
        retrived = {heading for _, heading, _ in sections}
        invented = [s for s in answer.sources if s not in retrived]
        if invented:
            print(f"Warning: answer cites sections that were not retrieved: {invented}")
            return None

    return answer  # an GuideAnswer object, not text


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()

    if len(sys.argv) != 2:
        print('Usage: python answer.py "your question"')
        raise SystemExit(1)

    chroma = chromadb.PersistentClient(path=CHROMA_PATH)
    try:
        collection = chroma.get_collection(COLLECTION)
    except NotFoundError:
        print("No index found. Run python index.py first.")
        raise SystemExit(1)

    guide_answer = answer_question(collection, sys.argv[1])
    if guide_answer:
        print(f"Answer: {guide_answer.answer}")
        if guide_answer.covered:
            print(f"sources: {guide_answer.sources}")
        else:
            print("Not covered by the guide")
