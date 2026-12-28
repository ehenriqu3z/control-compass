import json

import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
controls = json.load(open("data/controls.json"))
embeddings = np.load("data/embeddings.npy")


def vector_search(question, top=5):
    question_embedding = model.encode(question, normalize_embeddings=True)
    scores = embeddings @ question_embedding
    best = scores.argsort()[::-1][:top]
    return [controls[i] for i in best]
