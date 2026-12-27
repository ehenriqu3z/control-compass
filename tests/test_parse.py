"""Checks on the real catalog. Run `python download.py` first."""

import json

import pytest

from download import CATALOG_PATH
from parse import EXPECTED_CONTROLS, parse


@pytest.fixture(scope="module")
def controls():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["catalog"]
    return {record["id"]: record for record in parse(catalog)}


def test_count_and_unique_ids(controls):
    # Duplicate IDs would collapse in the dictionary and lower the count.
    assert len(controls) == EXPECTED_CONTROLS


def test_every_control_has_text(controls):
    assert all(c["statement"] and c["guidance"] for c in controls.values())


def test_no_leftover_markup(controls):
    text = " ".join(c["statement"] + c["guidance"] for c in controls.values())
    assert "{{" not in text
    assert "](#" not in text


def test_withdrawn_control_is_removed(controls):
    assert "AC-2(10)" not in controls


def test_blank_is_filled_with_its_label(controls):
    assert "a. Disable system access within [time period];" in controls["PS-4"]["statement"]


def test_blank_borrowed_from_another_control(controls):
    assert "[information inputs]" in controls["SI-10(1)"]["statement"]


def test_enhancement_knows_its_parent(controls):
    assert controls["AC-6(7)"]["parent_id"] == "AC-6"
    assert controls["AC-6"]["parent_id"] is None
