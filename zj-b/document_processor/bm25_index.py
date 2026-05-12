import json
import math
import os
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from django.conf import settings


_TOKEN_RE = re.compile(r"[a-zA-Z0-9]+|[\u4e00-\u9fff]")


def tokenize(text: str) -> List[str]:
    if not text:
        return []
    raw = _TOKEN_RE.findall(text.lower())
    tokens: List[str] = []
    chinese_chars: List[str] = []
    for token in raw:
        if len(token) == 1 and "\u4e00" <= token <= "\u9fff":
            chinese_chars.append(token)
        else:
            tokens.append(token)
    tokens.extend(chinese_chars)
    for i in range(len(chinese_chars) - 1):
        tokens.append(chinese_chars[i] + chinese_chars[i + 1])
    return tokens


@dataclass
class BM25Params:
    k1: float = 1.5
    b: float = 0.75


class BM25Index:
    def __init__(self, params: Optional[BM25Params] = None):
        self.params = params or BM25Params()
        self.documents: List[Dict[str, Any]] = []
        self.tokenized_corpus: List[List[str]] = []
        self._doc_freqs: List[Dict[str, int]] = []
        self._df: Dict[str, int] = {}
        self._idf: Dict[str, float] = {}
        self._doc_len: List[int] = []
        self._avgdl: float = 0.0

    def build(self) -> None:
        self._doc_freqs = []
        self._df = {}
        self._doc_len = []

        for tokens in self.tokenized_corpus:
            freqs: Dict[str, int] = {}
            for token in tokens:
                freqs[token] = freqs.get(token, 0) + 1
            self._doc_freqs.append(freqs)
            self._doc_len.append(len(tokens))
            for token in freqs.keys():
                self._df[token] = self._df.get(token, 0) + 1

        n_docs = len(self.tokenized_corpus)
        self._avgdl = (sum(self._doc_len) / n_docs) if n_docs else 0.0
        self._idf = {}
        for token, freq in self._df.items():
            self._idf[token] = math.log((n_docs - freq + 0.5) / (freq + 0.5) + 1.0)

    def clear(self) -> None:
        self.documents = []
        self.tokenized_corpus = []
        self.build()

    def add_documents(self, docs: List[Dict[str, Any]]) -> None:
        for doc in docs:
            self.documents.append(doc)
            self.tokenized_corpus.append(tokenize(doc.get("content", "")))
        self.build()

    def remove_ids(self, ids: List[str]) -> int:
        if not ids:
            return 0
        to_remove = set(map(str, ids))
        kept_documents: List[Dict[str, Any]] = []
        kept_tokens: List[List[str]] = []
        removed = 0
        for doc, tokens in zip(self.documents, self.tokenized_corpus):
            if str(doc.get("id")) in to_remove:
                removed += 1
                continue
            kept_documents.append(doc)
            kept_tokens.append(tokens)
        self.documents = kept_documents
        self.tokenized_corpus = kept_tokens
        if removed:
            self.build()
        return removed

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        if not query or not self.documents:
            return []

        query_tokens = tokenize(query)
        if not query_tokens:
            return []

        k1 = self.params.k1
        b = self.params.b
        avgdl = self._avgdl or 1.0

        scores: List[Tuple[int, float]] = []
        for idx, freqs in enumerate(self._doc_freqs):
            dl = self._doc_len[idx] or 1
            score = 0.0
            for token in query_tokens:
                tf = freqs.get(token, 0)
                if tf <= 0:
                    continue
                idf = self._idf.get(token, 0.0)
                denom = tf + k1 * (1.0 - b + b * (dl / avgdl))
                score += idf * (tf * (k1 + 1.0)) / denom
            if score > 0:
                scores.append((idx, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        results: List[Dict[str, Any]] = []
        for idx, score in scores[: max(1, int(top_k))]:
            doc = dict(self.documents[idx])
            doc["score"] = float(score)
            results.append(doc)
        return results


def _index_dir() -> str:
    path = os.path.join(settings.BASE_DIR, "bm25_indexes")
    os.makedirs(path, exist_ok=True)
    return path


def _index_path(collection_name: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9._-]+", "_", collection_name)
    return os.path.join(_index_dir(), f"{safe}.json")


_INDEX_CACHE: Dict[str, BM25Index] = {}


def get_bm25_index(collection_name: str) -> BM25Index:
    if collection_name in _INDEX_CACHE:
        return _INDEX_CACHE[collection_name]

    index = BM25Index()
    path = _index_path(collection_name)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            index.documents = data.get("documents", [])
            index.tokenized_corpus = data.get("tokenized_corpus", [])
            index.build()
        except Exception:
            index.clear()

    _INDEX_CACHE[collection_name] = index
    return index


def save_bm25_index(collection_name: str) -> None:
    index = get_bm25_index(collection_name)
    path = _index_path(collection_name)
    payload = {
        "documents": index.documents,
        "tokenized_corpus": index.tokenized_corpus,
    }
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    os.replace(tmp_path, path)


def delete_bm25_index(collection_name: str) -> None:
    _INDEX_CACHE.pop(collection_name, None)
    path = _index_path(collection_name)
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass

