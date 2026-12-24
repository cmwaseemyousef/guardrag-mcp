import hashlib
import math
import re
import uuid
from typing import List

import numpy as np
from pypdf import PdfReader
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from rank_bm25 import BM25Okapi


class HybridRAG:
    def __init__(self, collection_name: str = "guardrag_docs", vector_size: int = 256):
        self.collection_name = collection_name
        self.vector_size = vector_size

        # ഹെവി സെർവർ ഇല്ലാതെ ലോക്കൽ ഫോൾഡറിൽ Qdrant റൺ ചെയ്യുന്നു
        self.client = QdrantClient(path="local_qdrant_db")

        self.documents: List[str] = []
        self.bm25 = None

        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=self.vector_size, distance=Distance.COSINE),
            )

    def _tokenize(self, text: str) -> List[str]:
        """ടെക്സ്റ്റിനെ ചെറിയ വാക്കുകളായി (lowercase tokens) മാറ്റുന്നു."""
        return re.findall(r"[a-zA-Z0-9_]+", text.lower())

    def _embed_text(self, text: str) -> List[float]:
        """
        Lightweight Feature-Hashing Vector Embedding (NumPy മാത്രം).
        PyTorch/ONNX ഇല്ലാതെ തന്നെ CPU-വിൽ വളരെ വേഗത്തിൽ പ്രവർത്തിക്കും.
        """
        vec = np.zeros(self.vector_size, dtype=np.float32)
        tokens = self._tokenize(text)
        if not tokens:
            return vec.tolist()

        for token in tokens:
            # SHA-256 ഹാഷ് ഉപയോഗിച്ച് ഓരോ വാക്കിനെയും ഒരു വെക്റ്റർ ഇൻഡക്സിലേക്ക് മാറ്റുന്നു
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "little") % self.vector_size
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vec[idx] += sign

        # L2 Normalization (Cosine similarity കൃത്യമാകാൻ)
        norm = math.sqrt(float(np.dot(vec, vec)))
        if norm > 0:
            vec /= norm
        return vec.tolist()

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        """വലിയ ടെക്സ്റ്റിനെ ചെറിയ കഷണങ്ങളായി (Chunks) മുറിക്കുന്നു."""
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end].strip()
            if len(chunk) > 30:
                chunks.append(chunk)
            start += chunk_size - overlap
        return chunks

    def ingest_text(self, raw_text: str) -> int:
        """ടെക്സ്റ്റ് ചങ്കുകളാക്കി Qdrant-ലും BM25-ലും സേവ് ചെയ്യുന്നു."""
        chunks = self.chunk_text(raw_text)
        if not chunks:
            return 0

        points = [
            PointStruct(
                id=str(uuid.uuid4()),
                vector=self._embed_text(chunk),
                payload={"text": chunk},
            )
            for chunk in chunks
        ]
        self.client.upsert(collection_name=self.collection_name, points=points)

        self.documents.extend(chunks)
        tokenized_docs = [self._tokenize(doc) for doc in self.documents]
        self.bm25 = BM25Okapi(tokenized_docs)
        return len(chunks)

    def ingest_pdf(self, file_path: str) -> int:
        """PDF ഫയൽ വായിച്ച് ingest_text വഴി സേവ് ചെയ്യുന്നു."""
        reader = PdfReader(file_path)
        full_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        return self.ingest_text(full_text)

    def hybrid_search(self, query: str, top_k: int = 3) -> List[str]:
        """Vector Search (Qdrant) + Keyword Search (BM25) ചേർത്ത് മികച്ച ഉത്തരം കണ്ടെത്തുന്നു."""
        results: List[str] = []

        # 1. Vector Search (Qdrant)
        query_vector = self._embed_text(query)
        response = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
        )
        for hit in response.points:
            text = hit.payload.get("text", "")
            if text and text not in results:
                results.append(text)

        # 2. Keyword Search (BM25)
        if self.bm25 and self.documents:
            scores = self.bm25.get_scores(self._tokenize(query))
            top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
            for idx in top_indices:
                doc = self.documents[idx]
                if doc not in results:
                    results.append(doc)

        return results[:top_k]
