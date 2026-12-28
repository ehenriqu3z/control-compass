import json

from search import search

questions = [json.loads(line) for line in open("questions.jsonl")]
practice = [q for q in questions if q["split"] == "tune" and q["controls"]]

hits = 0
for q in practice:
    found = [control["id"] for control in search(q["question"])]
    hit = any(control_id in found for control_id in q["controls"])
    hits += hit
    print("HIT " if hit else "MISS", q["controls"], q["question"])

print(f"\nRecall@5: {hits} of {len(practice)}")
