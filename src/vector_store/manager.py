import json
import os
import re
from typing import Any, Dict, List, Tuple


class VectorStoreManager:
    def __init__(self, persist_dir: str = "./data/vector_db"):
        self.persist_dir = persist_dir
        os.makedirs(self.persist_dir, exist_ok=True)
        self._documents: List[Dict[str, Any]] = []
        self._vectors: List[Dict[str, float]] = []
        self._vocabulary: List[str] = []

    def index_documents(self, chunks: List[Dict[str, Any]]):
        self._documents = chunks
        self._vocabulary = self._build_vocabulary(chunks)
        self._vectors = [self._text_to_vector(chunk["text"]) for chunk in chunks]
        self._save_index()
        return len(chunks)

    def search(self, query: str, top_k: int = 4) -> List[Dict[str, Any]]:
        if not self._documents:
            return []
        query_vector = self._text_to_vector(query)
        similarities = [self._cosine_similarity(query_vector, vector) for vector in self._vectors]
        ranked_indices = sorted(range(len(similarities)), key=lambda idx: similarities[idx], reverse=True)[:top_k]
        results = []
        for idx in ranked_indices:
            chunk = self._documents[idx]
            results.append({
                "text": chunk["text"],
                "metadata": {
                    "doc_id": chunk["doc_id"],
                    "page_number": chunk["page_number"],
                    "chunk_id": chunk.get("chunk_id"),
                },
                "score": float(similarities[idx]),
            })
        return results

    def _save_index(self):
        payload = {"documents": self._documents}
        with open(os.path.join(self.persist_dir, "index.json"), "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)

    def _build_vocabulary(self, chunks: List[Dict[str, Any]]) -> List[str]:
        tokens = set()
        for chunk in chunks:
            tokens.update(re.findall(r"\b\w+\b", chunk["text"].lower()))
        return sorted(tokens)

    def _text_to_vector(self, text: str) -> Dict[str, float]:
        counts: Dict[str, float] = {}
        for token in re.findall(r"\b\w+\b", text.lower()):
            counts[token] = counts.get(token, 0.0) + 1.0
        return counts

    def _cosine_similarity(self, vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
        numerator = sum(vec_a.get(token, 0.0) * vec_b.get(token, 0.0) for token in set(vec_a) | set(vec_b))
        norm_a = sum(value * value for value in vec_a.values()) ** 0.5
        norm_b = sum(value * value for value in vec_b.values()) ** 0.5
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return numerator / (norm_a * norm_b)
