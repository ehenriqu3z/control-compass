"""Turn NIST's nested catalog into a flat list with one record per control."""

import json
import re

from download import CATALOG_PATH

CONTROLS_PATH = CATALOG_PATH.parent / "controls.json"
EXPECTED_CONTROLS = 1014

PLACEHOLDER = re.compile(r"\{\{\s*insert: param, (\S+)\s*\}\}")
LINK = re.compile(r"\[([^\]]+)\]\(#[^)]+\)")


# --- Piece 1: walk the nested file ---

def walk(catalog):
    """Yield (control, family title, parent control) for every entry."""
    for family in catalog["groups"]:
        for control in family["controls"]:
            yield control, family["title"], None
            for enhancement in control.get("controls", []):
                yield enhancement, family["title"], control


def is_withdrawn(control):
    return any(
        prop["name"] == "status" and prop["value"] == "withdrawn"
        for prop in control.get("props", [])
    )


# --- Piece 2: fill in the blanks ---

def collect_params(catalog):
    """Gather every blank in one place, because some controls borrow another's."""
    return {
        param["id"]: param
        for control, _, _ in walk(catalog)
        for param in control.get("params", [])
    }


def clean(text, params):
    """Replace placeholders with readable labels and links with their text."""

    def fill(match):
        param = params[match.group(1)]
        if "select" in param:
            # A choice can contain another placeholder, so clean it too.
            choices = [clean(choice, params) for choice in param["select"]["choice"]]
            return f"[choose: {'; '.join(choices)}]"
        return f"[{param['label']}]"

    text = PLACEHOLDER.sub(fill, text)
    return LINK.sub(r"\1", text).strip()


# --- Piece 3: collect the text ---

def get_label(item):
    """Return NIST's display label, such as 'AC-2(1)' or 'a.'."""
    for prop in item.get("props", []):
        if prop["name"] == "label" and "class" not in prop:
            return prop["value"]
    return ""


def get_lines(part, params):
    """Return a part's text as a list of lines, including its nested items."""
    line = f"{get_label(part)} {clean(part.get('prose', ''), params)}".strip()
    lines = [line] if line else []
    for child in part.get("parts", []):
        lines += get_lines(child, params)
    return lines


def get_section(control, name, params):
    lines = []
    for part in control["parts"]:
        if part["name"] == name:
            lines += get_lines(part, params)
    return "\n".join(lines)


# --- Piece 4: build the records ---

def parse(catalog):
    params = collect_params(catalog)
    records = []
    for control, family, parent in walk(catalog):
        if is_withdrawn(control):
            continue
        records.append({
            "id": get_label(control),
            "title": control["title"],
            "family": family,
            "parent_id": get_label(parent) if parent else None,
            "parent_title": parent["title"] if parent else None,
            "statement": get_section(control, "statement", params),
            "guidance": get_section(control, "guidance", params),
        })
    return records


if __name__ == "__main__":
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["catalog"]
    records = parse(catalog)
    if len(records) != EXPECTED_CONTROLS:
        raise SystemExit(f"Expected {EXPECTED_CONTROLS} controls, got {len(records)}")
    CONTROLS_PATH.write_text(
        json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved {len(records)} controls to {CONTROLS_PATH}")
