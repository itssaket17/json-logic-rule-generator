from typing import List, Dict, Any

import numpy as np
from sentence_transformers import SentenceTransformer

from sample_store_keys import SAMPLE_STORE_KEYS

# Use a small, fast open-source embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
_model = SentenceTransformer(MODEL_NAME)


def embed_texts(texts: List[str]) -> np.ndarray:
    embeddings = _model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
    return embeddings.astype(np.float32)


def cosine_similarity_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    # a, b are already normalized by the model, but we keep this for safety
    a_norm = a / np.linalg.norm(a, axis=1, keepdims=True)
    b_norm = b / np.linalg.norm(b, axis=1, keepdims=True)
    return np.dot(a_norm, b_norm.T)


KEY_TEXTS: List[str] = [
    f"{k['label']} ({k['value']}, group: {k['group']})" for k in SAMPLE_STORE_KEYS
]

KEY_EMBEDDINGS: np.ndarray = embed_texts(KEY_TEXTS)


def get_top_k_keys_for_prompt(prompt_embedding: np.ndarray, k: int = 8) -> List[Dict[str, Any]]:
    sims = cosine_similarity_matrix(prompt_embedding, KEY_EMBEDDINGS)[0]
    indices = np.argsort(sims)[::-1][:k]
    results = []
    for idx in indices:
        key = SAMPLE_STORE_KEYS[idx]
        results.append(
            {
                "value": key["value"],
                "label": key["label"],
                "group": key["group"],
                "similarity": float(sims[idx]),
            }
        )
    return results


def embed_prompt(prompt: str) -> np.ndarray:
    return embed_texts([prompt])
