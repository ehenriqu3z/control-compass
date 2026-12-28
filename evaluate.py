import json

from search import search
from vectors import vector_search
from hybrid import hybrid_search

questions = [json.loads(line) for line in open("questions.jsonl")]
practice = [q for q in questions if q["split"] == "tune" and q["controls"]]


def recall(search_function):
    hits = 0
    for q in practice:
        found = [control["id"] for control in search_function(q["question"])]
        hit = any(control_id in found for control_id in q["controls"])
        hits += hit
        print("HIT " if hit else "MISS", q["controls"], q["question"])
    return hits


keyword_hits = recall(search)
print()
vector_hits = recall(vector_search)
print()
hybrid_hits = recall(hybrid_search)

print(f"\nKeyword recall@5: {keyword_hits} of {len(practice)}")
print(f"Vector recall@5:  {vector_hits} of {len(practice)}")
print(f"Hybrid recall@5:  {hybrid_hits} of {len(practice)}")
