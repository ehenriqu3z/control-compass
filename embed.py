import json

import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
controls = json.load(open("data/controls.json"))

texts = [control["title"] + "\n" + control["statement"] for control in controls]
embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

np.save("data/embeddings.npy", embeddings)
print("Saved", embeddings.shape)
