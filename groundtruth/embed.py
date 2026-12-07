"""Embeddings from the local Ollama server."""

import json
import math
import urllib.request

URL = "http://localhost:11434/api/embed"
MODEL = "nomic-embed-text"


def embed(texts: list[str], batch_size: int = 64) -> list[list[float]]:
    vectors: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        body = json.dumps({"model": MODEL, "input": texts[i : i + batch_size]}).encode()
        request = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=300) as response:
            vectors.extend(json.load(response)["embeddings"])
    return vectors


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    return dot / (math.hypot(*a) * math.hypot(*b))
