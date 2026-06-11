"""Vector store service for document search."""
import os
import json
import hashlib
from typing import List, Dict, Any, Optional
import numpy as np
import faiss
from cachetools import TTLCache
from app.config import settings
from app.logging import logger


class VectorStore:
    """Vector store for document search using FAISS with fastembed."""

    def __init__(self):
        self.dimension = settings.VECTOR_DIMENSION
        self.index_path = os.path.join(settings.VECTOR_STORE_PATH, "index.faiss")
        self.metadata_path = os.path.join(settings.VECTOR_STORE_PATH, "metadata.json")
        os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
        self.index = faiss.IndexFlatL2(self.dimension)
        if os.path.exists(self.index_path):
            try:
                self.index = faiss.read_index(self.index_path)
                logger.info("loaded_existing_index", vector_count=self.index.ntotal)
            except Exception as e:
                logger.warning("failed_to_load_index", error=str(e))
        self.metadata: List[Dict[str, Any]] = []
        if os.path.exists(self.metadata_path):
            try:
                with open(self.metadata_path, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)
                logger.info("loaded_metadata", document_count=len(self.metadata))
            except Exception as e:
                logger.warning("failed_to_load_metadata", error=str(e))
        self.search_cache = TTLCache(maxsize=1000, ttl=settings.DOCS_CACHE_TTL)
        self._embedding_model = None

    def _get_embedding_model(self):
        if self._embedding_model is None:
            try:
                from fastembed import TextEmbedding
                self._embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5", threads=1)
                actual_dim = 384
                if actual_dim != self.dimension:
                    logger.warning("dimension_mismatch", config_dim=self.dimension, model_dim=actual_dim)
                    self.dimension = actual_dim
                logger.info("loaded_embedding_model", dimension=self.dimension, backend="fastembed")
            except ImportError:
                logger.warning("fastembed not installed. Falling back to TF-IDF-like keyword matching.")
                self._embedding_model = None
        return self._embedding_model

    def _embed_texts(self, texts: List[str]) -> np.ndarray:
        model = self._get_embedding_model()
        if model is not None:
            embeddings = list(model.embed(texts))
            return np.array(embeddings, dtype=np.float32)
        word_to_idx: Dict[str, int] = {}
        for text in texts:
            for word in text.lower().split():
                if word not in word_to_idx:
                    word_to_idx[word] = len(word_to_idx)
        if not word_to_idx:
            return np.zeros((len(texts), self.dimension), dtype=np.float32)
        vectors = np.zeros((len(texts), self.dimension), dtype=np.float32)
        for i, text in enumerate(texts):
            words = text.lower().split()
            for word in words:
                idx = word_to_idx.get(word, 0)
                if idx < self.dimension:
                    vectors[i, idx] += 1.0
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        vectors = vectors / norms
        return vectors

    def _hash_text(self, text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()[:16]

    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        if not documents:
            return
        texts = [doc.get("content", "") for doc in documents]
        vectors = self._embed_texts(texts)
        if vectors.shape[1] != self.index.d:
            logger.info("recreating_index", new_dimension=vectors.shape[1])
            self.index = faiss.IndexFlatL2(vectors.shape[1])
        self.index.add(vectors)
        for doc in documents:
            self.metadata.append(doc)
        self._save()
        logger.info("added_documents", added=len(documents), total=self.index.ntotal)

    def search(self, query: str, k: int = 5, language: Optional[str] = None) -> List[Dict[str, Any]]:
        cache_key = self._hash_text(f"{query}_{k}_{language}")
        if cache_key in self.search_cache:
            return self.search_cache[cache_key]
        if self.index.ntotal == 0:
            logger.warning("Vector store is empty — no documents indexed yet")
            return []
        query_vector = self._embed_texts([query])
        k_actual = min(k, self.index.ntotal)
        distances, indices = self.index.search(query_vector, k_actual)
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.metadata) and idx >= 0:
                doc = dict(self.metadata[idx])
                doc["similarity_score"] = round(float(1.0 / (1.0 + distances[0][i])), 4)
                doc["distance"] = round(float(distances[0][i]), 4)
                results.append(doc)
        if language:
            results = [doc for doc in results if doc.get("language") == language]
        self.search_cache[cache_key] = results
        logger.info("search_complete", query=query, result_count=len(results))
        return results

    def get_document_count(self) -> int:
        return int(self.index.ntotal) if self.index is not None else 0

    def _save(self) -> None:
        try:
            faiss.write_index(self.index, self.index_path)
            with open(self.metadata_path, "w", encoding="utf-8") as f:
                json.dump(self.metadata, f, ensure_ascii=False, default=str)
            logger.debug("saved_index_and_metadata", vectors=self.index.ntotal)
        except Exception as e:
            logger.error("save_failed", error=str(e))
