import os
import pickle
import re
from typing import List


class TextClassifier:
    def __init__(self, model_path: str = "./models/tf_classifier.pkl"):
        self.model_path = model_path
        self.model = None
        self.vectorizer = None
        self.is_trained = False
        self.labels = ["Artificial Intelligence", "Cyber Security", "Cloud Computing", "Robotics", "Unknown"]
        self._load()

    def _load(self):
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, "rb") as handle:
                    payload = pickle.load(handle)
                if isinstance(payload, dict):
                    model = payload.get("model")
                    vectorizer = payload.get("vectorizer")
                    if isinstance(model, dict) and isinstance(vectorizer, dict):
                        self.model = model
                        self.vectorizer = vectorizer
                        self.is_trained = True
                    else:
                        self.model = None
                        self.vectorizer = None
                        self.is_trained = False
                else:
                    self.model = None
                    self.vectorizer = None
                    self.is_trained = False
            except Exception:
                self.vectorizer = None
                self.model = None
                self.is_trained = False
        else:
            self.vectorizer = None
            self.model = None
            self.is_trained = False

    def train(self, texts: List[str], labels: List[str]):
        self.vectorizer = {label: {} for label in self.labels}
        for text, label in zip(texts, labels):
            real_label = label if label in self.labels else "Unknown"
            counts = self.vectorizer.get(real_label, {})
            for token in re.findall(r"\b\w+\b", text.lower()):
                counts[token] = counts.get(token, 0) + 1
            self.vectorizer[real_label] = counts
        self.model = self.vectorizer
        self.is_trained = True
        self._save()

    def predict(self, text: str) -> str:
        if not self.is_trained or not isinstance(self.model, dict) or not isinstance(self.vectorizer, dict):
            return "Unknown"
        signature = self._keyword_signature([text])[0]
        scores = {}
        for label in self.labels:
            label_signature = self.model.get(label, {})
            if isinstance(label_signature, dict):
                score = 0
                for token, val in signature.items():
                    score += val * label_signature.get(token, 0)
                scores[label] = score
            else:
                scores[label] = 0
        if not scores:
            return "Unknown"
        return max(scores, key=scores.get)

    def _save(self):
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, "wb") as handle:
            pickle.dump({"model": self.model, "vectorizer": self.vectorizer}, handle)

    def _keyword_signature(self, texts: List[str]) -> List[dict]:
        signatures = []
        for text in texts:
            tokens = re.findall(r"\b\w+\b", text.lower())
            counts = {}
            for token in tokens:
                counts[token] = counts.get(token, 0) + 1
            signatures.append(counts)
        return signatures
