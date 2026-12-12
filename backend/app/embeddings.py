from __future__ import annotations

import os
from functools import lru_cache
from typing import Iterable

import numpy as np

# Same embedding model as before; fastembed runs it through ONNX, so the
# service does not need PyTorch (which alone used more than 512 MB of RAM).
DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Older deployments may still set EMBED_MODEL_NAME to a torch name.
_MODEL_ALIASES = {
    "all-MiniLM-L6-v2": DEFAULT_MODEL,
    "sentence-transformers/all-MiniLM-L6-v2": DEFAULT_MODEL,
}


def model_name() -> str:
    raw = (os.getenv("EMBED_MODEL_NAME") or DEFAULT_MODEL).strip()
    return _MODEL_ALIASES.get(raw, raw)


@lru_cache(maxsize=1)
def _model():
    # Lazy import: nothing heavy is loaded while the app starts up.
    from fastembed import TextEmbedding

    return TextEmbedding(
        model_name=model_name(),
        cache_dir=os.getenv("EMBED_CACHE_DIR") or None,
    )


def embed_documents(texts: Iterable[str], batch_size: int = 16) -> np.ndarray:
    vectors = list(_model().embed(list(texts), batch_size=max(1, int(batch_size))))
    if not vectors:
        return np.zeros((0, 0), dtype="float32")
    return np.asarray(vectors, dtype="float32")


def embed_query(text: str) -> np.ndarray:
    vector = next(iter(_model().query_embed([text])))
    return np.asarray(vector, dtype="float32").reshape(1, -1)
