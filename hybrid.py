from search import controls, search
from vectors import vector_search


def hybrid_search(question, top=5):
    points = {control["id"]: 0 for control in controls}
    for search_function in [search, vector_search]:
        results = search_function(question, top=len(controls))
        for rank, control in enumerate(results, start=1):
            points[control["id"]] += 1 / (60 + rank)
    ranked = sorted(controls, key=lambda c: points[c["id"]], reverse=True)
    return ranked[:top]
