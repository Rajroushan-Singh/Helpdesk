
import json
import re
from pathlib import Path

import faiss
import numpy as np

from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder

from config.settings import (
    VECTOR_STORE_DIR,
    EMBEDDING_MODEL,
)


class HybridPolicyRetriever:

    def __init__(
        self,
        candidate_k=20,
        top_k=5,
        rrf_constant=60
    ):
        self.candidate_k = candidate_k
        self.top_k = top_k
        self.rrf_constant = rrf_constant

        print("Loading FAISS index...")
        self.index = faiss.read_index(
            str(VECTOR_STORE_DIR / "faiss.index")
        )

        print("Loading policy chunks...")
        with open(
            VECTOR_STORE_DIR / "chunks.json",
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        self.chunks = (
            data["chunks"] if isinstance(data, dict) else data
        )

        if self.index.ntotal != len(self.chunks):
            raise ValueError(
                f"Index contains {self.index.ntotal} vectors, "
                f"but chunks.json contains {len(self.chunks)} chunks."
            )

        print("Loading embedding model...")
        self.embedding_model = SentenceTransformer(
            EMBEDDING_MODEL
        )

        print("Building BM25 index...")
        self.tokenized_chunks = [
            self.tokenize(chunk["text"])
            for chunk in self.chunks
        ]

        self.bm25 = BM25Okapi(self.tokenized_chunks)

        print("Loading cross-encoder...")
        self.reranker = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2",
            max_length=512
        )

        print("Hybrid retriever initialized successfully.")

    @staticmethod
    def tokenize(text):
        return re.findall(
            r"\b[\w'-]+\b",
            text.lower()
        )

    def dense_search(self, query):
        query_embedding = self.embedding_model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True
        ).astype(np.float32)

        k = min(self.candidate_k, self.index.ntotal)

        scores, indices = self.index.search(
            query_embedding,
            k
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue

            results.append({
                "index": int(idx),
                "dense_score": float(score)
            })

        return results

    def sparse_search(self, query):
        query_tokens = self.tokenize(query)

        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        ranked_indices = np.argsort(scores)[::-1]

        results = []

        for idx in ranked_indices[:self.candidate_k]:
            score = float(scores[idx])

            if score <= 0:
                continue

            results.append({
                "index": int(idx),
                "bm25_score": score
            })

        return results

    def reciprocal_rank_fusion(
        self,
        dense_results,
        sparse_results
    ):
        fused_scores = {}

        for results in [dense_results, sparse_results]:

            for rank, result in enumerate(results, start=1):

                idx = result["index"]

                fused_scores[idx] = (
                    fused_scores.get(idx, 0.0)
                    + 1.0 / (self.rrf_constant + rank)
                )

        return sorted(
            fused_scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

    
    def rerank(self, query, fused_results):

        if not fused_results:
            return []

        candidate_indices = [
            idx for idx, _ in fused_results
        ]

        pairs = [
            (query, self.chunks[idx]["text"])
            for idx in candidate_indices
        ]

        scores = self.reranker.predict(
            pairs,
            show_progress_bar=False
        )

        ranked_results = []

        for (idx, rrf_score), rerank_score in zip(
            fused_results,
            scores
        ):
            chunk = self.chunks[idx].copy()

            chunk["_index"] = idx
            chunk["rrf_score"] = float(rrf_score)
            chunk["rerank_score"] = float(rerank_score)

            ranked_results.append(chunk)

        ranked_results.sort(
            key=lambda item: item["rerank_score"],
            reverse=True
        )

        return ranked_results[:self.top_k]

    def search(self, query):

        dense_results = self.dense_search(query)
        sparse_results = self.sparse_search(query)

        fused_results = self.reciprocal_rank_fusion(
            dense_results,
            sparse_results
        )

        dense_scores = {
            item["index"]: item["dense_score"]
            for item in dense_results
        }

        sparse_scores = {
            item["index"]: item["bm25_score"]
            for item in sparse_results
        }

        results = self.rerank(query, fused_results)

        for result in results:
            idx = result["_index"]

            result["dense_score"] = dense_scores.get(idx)
            result["bm25_score"] = sparse_scores.get(idx)

        return results

