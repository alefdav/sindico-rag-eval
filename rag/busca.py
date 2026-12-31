"""Busca por similaridade, com reranking opcional. Tudo roda localmente."""
import time

import numpy as np

from rag.textos import Trecho

EMBEDDING = ("BAAI/bge-m3", "5617a9f61b028005a4858fdac845db406aefb181")
RERANKER = ("BAAI/bge-reranker-v2-m3", "953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e")
CANDIDATOS = 20
FINAIS = 5


class Buscador:
    def __init__(self) -> None:
        from sentence_transformers import CrossEncoder, SentenceTransformer

        self.embedding = SentenceTransformer(EMBEDDING[0], revision=EMBEDDING[1], device="cpu")
        self.reranker = CrossEncoder(RERANKER[0], revision=RERANKER[1], device="cpu", max_length=512)
        self.vetores: dict[tuple[str, ...], np.ndarray] = {}
        self.embedding.encode(["aquecimento"])
        self.reranker.predict([("aquecimento", "aquecimento")])

    def indexar(self, trechos: list[Trecho]) -> np.ndarray:
        chave = tuple(t.texto for t in trechos)
        if chave not in self.vetores:
            self.vetores[chave] = self.embedding.encode(list(chave), normalize_embeddings=True)
        return self.vetores[chave]

    def buscar(self, pergunta: str, trechos: list[Trecho], rerank: bool) -> tuple[list[Trecho], float]:
        """Devolve os trechos finais e o tempo de busca em milissegundos (sem a indexação)."""
        vetores = self.indexar(trechos)
        t0 = time.perf_counter()
        notas = vetores @ self.embedding.encode(pergunta, normalize_embeddings=True)
        ordem = np.argsort(-notas)[: CANDIDATOS if rerank else FINAIS]
        candidatos = [trechos[i] for i in ordem]
        if rerank:
            notas = self.reranker.predict([(pergunta, t.texto) for t in candidatos])
            candidatos = [candidatos[i] for i in np.argsort(-notas)[:FINAIS]]
        return candidatos, (time.perf_counter() - t0) * 1000
