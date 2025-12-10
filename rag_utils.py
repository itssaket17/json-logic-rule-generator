from typing import List, Dict, Any

import numpy as np

from policy_docs import POLICY_DOCS
from embedding_utils import embed_texts, cosine_similarity_matrix

POLICY_TEXTS = [doc["text"] for doc in POLICY_DOCS]
POLICY_EMBEDDINGS = embed_texts(POLICY_TEXTS)

def get_top_policy_docs(prompt_embedding: np.ndarray, k: int = 2) -> List[Dict[str, Any]]:
    sims = cosine_similarity_matrix(prompt_embedding, POLICY_EMBEDDINGS)[0]
    indices = np.argsort(sims)[::-1][:k]
    results = []
    for idx in indices:
        doc = POLICY_DOCS[idx]
        results.append(
            {
                "id": doc["id"],
                "title": doc["title"],
                "text": doc["text"],
                "similarity": float(sims[idx]),
            }
        )
    return results
