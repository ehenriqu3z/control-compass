"""Checks that the question set and its answer key are valid."""

import json
from collections import Counter
from pathlib import Path

from download import CATALOG_PATH
from parse import parse

QUESTIONS_PATH = Path(__file__).parent.parent / "questions.jsonl"
QUESTIONS = [json.loads(line) for line in QUESTIONS_PATH.read_text().splitlines()]


def test_size_and_split():
    assert len({q["id"] for q in QUESTIONS}) == 50
    assert len({q["question"] for q in QUESTIONS}) == 50
    assert Counter(q["split"] for q in QUESTIONS) == {"tune": 20, "test": 30}


def test_answer_key_uses_real_controls():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["catalog"]
    real_ids = {control["id"] for control in parse(catalog)}
    for q in QUESTIONS:
        assert set(q["controls"]) <= real_ids, q["id"]


def test_only_not_covered_questions_have_no_controls():
    for q in QUESTIONS:
        assert (q["type"] == "not_covered") == (not q["controls"]), q["id"]
