import os
from flask import current_app
import chromadb
from chromadb.utils import embedding_functions


class ChromaDBService:
    """
    Wrapper around ChromaDB for storing and retrieving company knowledge.
    Uses sentence-transformers for local embedding generation.
    """

    _client = None
    _collection = None

    def _get_collection(self):
        if self._collection is not None:
            return self._collection

        persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chromadb/collections")
        collection_name = os.getenv("CHROMA_COLLECTION_NAME", "company_knowledge")

        os.makedirs(persist_dir, exist_ok=True)
        client = chromadb.PersistentClient(path=persist_dir)

        ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )

        self._collection = client.get_or_create_collection(
            name=collection_name,
            embedding_function=ef,
            metadata={"hnsw:space": "cosine"},
        )
        return self._collection

    def add_document(self, doc_id: str, text: str, metadata: dict = None) -> None:
        """Add or update a document in the knowledge base."""
        collection = self._get_collection()
        collection.upsert(
            ids=[doc_id],
            documents=[text],
            metadatas=[metadata or {}],
        )

    def add_documents_bulk(self, documents: list[dict]) -> None:
        """
        Bulk add documents.
        Each dict must have: id (str), text (str), metadata (dict, optional)
        """
        collection = self._get_collection()
        collection.upsert(
            ids=[d["id"] for d in documents],
            documents=[d["text"] for d in documents],
            metadatas=[d.get("metadata", {}) for d in documents],
        )

    def query(self, query_text: str, n_results: int = 5) -> list[str]:
        """Semantic search — returns list of matching document strings."""
        collection = self._get_collection()
        count = collection.count()
        if count == 0:
            return []

        n_results = min(n_results, count)
        results = collection.query(
            query_texts=[query_text],
            n_results=n_results,
        )
        return results["documents"][0] if results["documents"] else []

    def query_with_metadata(self, query_text: str, n_results: int = 5) -> list[dict]:
        """Returns docs with their metadata."""
        collection = self._get_collection()
        count = collection.count()
        if count == 0:
            return []

        n_results = min(n_results, count)
        results = collection.query(
            query_texts=[query_text],
            n_results=n_results,
        )
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        return [{"text": d, "metadata": m} for d, m in zip(docs, metas)]

    def delete_document(self, doc_id: str) -> None:
        collection = self._get_collection()
        collection.delete(ids=[doc_id])

    def collection_count(self) -> int:
        return self._get_collection().count()
