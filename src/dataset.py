"""Deterministic split shared by training and pipeline evaluation."""

import csv

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

STOP_WORDS = ["the", "a", "an", "of", "this", "is", "at", "or", "was", "were", "on", "to", "our", "we"]


def build_model():
    return Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words=STOP_WORDS)),
        ("classifier", LogisticRegression(C=10, max_iter=1000, random_state=42)),
    ])


def split_complaints(path):
    with path.open(newline="", encoding="utf-8") as data:
        rows = list(csv.DictReader(data))
    texts = [row["text"] for row in rows]
    labels = [row["label"] for row in rows]
    return train_test_split(texts, labels, test_size=0.25, random_state=42, stratify=labels)
