import re

from vectors import controls, vector_search

by_id = {control["id"]: control for control in controls}


def find_ids(question):
    ids = re.findall(r"[A-Z]{2}-\d+(?:\(\d+\))?", question.upper())
    return [control_id for control_id in dict.fromkeys(ids) if control_id in by_id]


def retrieve(question, top=10):
    exact = [by_id[control_id] for control_id in find_ids(question)]
    similar = [c for c in vector_search(question, top + len(exact)) if c not in exact]
    return (exact + similar)[:top]


if __name__ == "__main__":
    for question in [
        "What does ac-6(7) require?",
        "What does AC-99 require?",
        "Do we need MFA for everyone or just the admins?",
    ]:
        print("\n" + question)
        print("  IDs found:", find_ids(question))
        for control in retrieve(question):
            print("  ", control["id"], control["title"])
