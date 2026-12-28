import anthropic
import re

from prompt import RULES
from retrieve import retrieve

client = anthropic.Anthropic()


def make_source(control):
    lines = control["statement"].split("\n")
    lines.append("Guidance (explanation, not a requirement): " + control["guidance"])
    return {
        "type": "search_result",
        "source": control["id"],
        "title": control["id"] + " " + control["title"],
        "content": [{"type": "text", "text": line} for line in lines],
        "citations": {"enabled": True},
    }


def ask(question, controls):
    sources = [make_source(control) for control in controls]
    return client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=4000,
        system=RULES,
        messages=[
            {"role": "user", "content": sources + [{"type": "text", "text": question}]}
        ],
    )


def unsupported_ids(answer, controls):
    mentioned = set(re.findall(r"[A-Z]{2}-\d+(?:\(\d+\))?", answer))
    provided = {control["id"] for control in controls}
    return mentioned - provided


def answer_question(question):
    controls = retrieve(question)
    response = ask(question, controls)
    text = "".join(b.text for b in response.content if b.type == "text")
    bad_ids = unsupported_ids(text, controls)
    if bad_ids or response.stop_reason != "end_turn":
        text = "Answer withheld: it didn't pass the safety check."
    return {
        "answer": text,
        "sources": [control["id"] for control in controls],
        "bad_ids": sorted(bad_ids),
    }


if __name__ == "__main__":
    for question in [
        "What does AC-99 require?",
        "What's the fine if we violate GDPR?",
        "Someone quit and their login still works. How fast do we have to shut it off?",
    ]:
        result = answer_question(question)
        print("\nQ:", question)
        print("A:", result["answer"])
