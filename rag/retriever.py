import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import hashlib


EMBED_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"  # 한국어 지원


class WikiRetriever:
    def __init__(self, chroma_path: str):
        self.embedder = SentenceTransformer(EMBED_MODEL)
        self.client = chromadb.PersistentClient(path=chroma_path)
        self.collection = self.client.get_or_create_collection(
            name="wiki",
            metadata={"hnsw:space": "cosine"},
        )

    def _doc_id(self, doc: Dict) -> str:
        """파일 경로 기반 고유 ID 생성"""
        return hashlib.md5(doc["path"].encode()).hexdigest()

    def index(self, docs: List[Dict], force: bool = False):
        """
        문서 목록을 벡터 DB에 인덱싱합니다.
        force=True 이면 기존 데이터를 전부 지우고 재인덱싱합니다.
        """
        if force:
            self.client.delete_collection("wiki")
            self.collection = self.client.get_or_create_collection(
                name="wiki",
                metadata={"hnsw:space": "cosine"},
            )

        existing_ids = set(self.collection.get()["ids"])
        new_docs = [d for d in docs if self._doc_id(d) not in existing_ids]

        if not new_docs:
            print("[인덱서] 새로운 메모 없음 — 기존 인덱스 사용")
            return

        print(f"[인덱서] {len(new_docs)}개 메모 인덱싱 중...")
        embeddings = self.embedder.encode(
            [d["content"] for d in new_docs], show_progress_bar=True
        ).tolist()

        self.collection.add(
            ids=[self._doc_id(d) for d in new_docs],
            documents=[d["content"] for d in new_docs],
            metadatas=[{"title": d["id"], "path": d["path"]} for d in new_docs],
            embeddings=embeddings,
        )
        print(f"[인덱서] 완료")

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        쿼리와 가장 유사한 메모를 반환합니다.
        반환 형식: [{"title": ..., "path": ..., "content": ...}, ...]
        """
        total = self.collection.count()
        if total == 0:
            return []

        embedding = self.embedder.encode([query]).tolist()
        results = self.collection.query(
            query_embeddings=embedding,
            n_results=min(top_k, total),
            include=["documents", "metadatas"],
        )

        output = []
        for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
            output.append({
                "title": meta["title"],
                "path": meta["path"],
                "content": doc,
            })
        return output
