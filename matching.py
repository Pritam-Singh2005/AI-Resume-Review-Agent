"""Two ways to decide whether a resume has a skill: exact words, or similar meaning."""
import re
from functools import lru_cache

import numpy as np


def exact_match(resume: str, skill: str) -> bool:
    # Boundaries stop "Java" from matching inside "JavaScript".
    pattern = rf"(?<![\w+#]){re.escape(skill)}(?![\w+#])"
    return bool(re.search(pattern, resume, re.I))


def chunks(resume: str) -> list:
    """Short pieces compare better with a skill name than a whole resume does."""
    parts = re.split(r"[\n,;|•]+|\.\s", resume)
    return [p.strip(" -*:") for p in parts if len(p.strip(" -*:")) > 1]


@lru_cache(maxsize=1)
def load_model():
    # Imported here so the app still runs without this large package.
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


def similarity(resume: str, skill: str, model=None) -> float:
    """Highest cosine similarity between the skill and any piece of the resume."""
    pieces = chunks(resume)
    if not pieces:
        return 0.0
    model = model or load_model()
    vectors = model.encode(pieces + [skill], normalize_embeddings=True)
    return float(np.max(vectors[:-1] @ vectors[-1]))
