"""
Vector store implementation for RAG retrieval.
"""

from pathlib import Path
from typing import List, Optional

import torch
from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import Embeddings
from langchain_core.documents import Document as LangchainDocument
from sentence_transformers import SentenceTransformer

from me_engineering_assistant.utils.document_loader import load_documents


class SentenceTransformerEmbeddings(Embeddings):
    """Sentence transformer embeddings for LangChain."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize sentence transformer embeddings.

        Args:
            model_name: Hugging Face model name
        """
        self.model = SentenceTransformer(model_name)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed search documents."""
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def embed_query(self, text: str) -> List[float]:
        """Embed query text."""
        embedding = self.model.encode([text], convert_to_numpy=True)
        return embedding[0].tolist()


class ECUVectorStore:
    """Vector store for ECU documents."""

    def __init__(
        self,
        embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        vector_store_path: Optional[Path] = None,
    ):
        """
        Initialize ECU vector store.

        Args:
            embedding_model_name: Name of the embedding model
            vector_store_path: Path to save/load vector stores
        """
        self.embeddings = SentenceTransformerEmbeddings(embedding_model_name)
        self.vector_store_path = Path(vector_store_path) if vector_store_path else Path("data/vector_stores")
        self.vector_store_path.mkdir(parents=True, exist_ok=True)

        self.stores: dict[str, FAISS] = {}

    def create_index(
        self,
        documents: dict[str, List[LangchainDocument]],
        save: bool = True,
    ) -> dict[str, FAISS]:
        """
        Create FAISS indices for document series.

        Args:
            documents: Dictionary of document series to documents
            save: Whether to save the indices to disk

        Returns:
            Dictionary of FAISS vector stores
        """
        for series, docs in documents.items():
            if not docs:
                print(f"Warning: No documents found for series '{series}'")
                continue

            # Create FAISS index
            vector_store = FAISS.from_documents(
                documents=docs,
                embedding=self.embeddings,
            )

            self.stores[series] = vector_store

            if save:
                self._save_index(series, vector_store)

        return self.stores

    def _save_index(self, series: str, vector_store: FAISS) -> None:
        """Save vector store to disk."""
        index_path = self.vector_store_path / f"{series}_faiss.index"

        # Save FAISS index
        vector_store.save_local(str(index_path.parent), index_path.stem)

        print(f"Saved vector store for '{series}' to {index_path}")

    def load_index(self, series: str) -> Optional[FAISS]:
        """
        Load vector store from disk.

        Args:
            series: Series name to load

        Returns:
            FAISS vector store or None if not found
        """
        index_name = f"{series}_faiss"
        faiss_file = self.vector_store_path / f"{index_name}.faiss"

        if not faiss_file.exists():
            print(f"Warning: No saved index found for series '{series}'")
            return None

        try:
            vector_store = FAISS.load_local(
                folder_path=str(self.vector_store_path),
                index_name=index_name,
                embeddings=self.embeddings,
                allow_dangerous_deserialization=True,
            )
            self.stores[series] = vector_store
            print(f"Loaded vector store for '{series}' from {faiss_file}")
            return vector_store
        except Exception as e:
            print(f"Error loading index for '{series}': {e}")
            return None

    def load_or_create(
        self,
        docs_path: Path,
        force_recreate: bool = False,
    ) -> dict[str, FAISS]:
        """
        Load existing indices or create new ones.

        Args:
            docs_path: Path to documents
            force_recreate: Force recreation of indices

        Returns:
            Dictionary of FAISS vector stores
        """
        if force_recreate:
            documents = load_documents(docs_path)
            return self.create_index(documents)

        # Try to load existing indices
        for series in ["ecu_700", "ecu_800"]:
            self.load_index(series)

        # Check if we need to create missing indices
        if len(self.stores) < 2:
            documents = load_documents(docs_path)
            for series, docs in documents.items():
                if series not in self.stores and docs:
                    self.create_index({series: docs})

        return self.stores

    def retrieve(
        self,
        series: str,
        query: str,
        k: int = 3,
    ) -> List[LangchainDocument]:
        """
        Retrieve documents for a series.

        Args:
            series: Series name (ecu_700 or ecu_800)
            query: Query string
            k: Number of documents to retrieve

        Returns:
            List of retrieved documents
        """
        if series not in self.stores:
            print(f"Warning: Series '{series}' not found in stores")
            return []

        vector_store = self.stores[series]
        docs = vector_store.similarity_search(query, k=k)
        return docs


class DocumentRetriever:
    """High-level document retriever."""

    def __init__(
        self,
        vector_store: ECUVectorStore,
        top_k: int = 3,
    ):
        """
        Initialize document retriever.

        Args:
            vector_store: ECU vector store
            top_k: Number of documents to retrieve per series
        """
        self.vector_store = vector_store
        self.top_k = top_k

    def retrieve_from_700(self, query: str) -> List[LangchainDocument]:
        """Retrieve from ECU-700 series."""
        return self.vector_store.retrieve("ecu_700", query, k=self.top_k)

    def retrieve_from_800(self, query: str) -> List[LangchainDocument]:
        """Retrieve from ECU-800 series."""
        return self.vector_store.retrieve("ecu_800", query, k=self.top_k)

    def retrieve_from_all(self, query: str) -> dict[str, List[LangchainDocument]]:
        """Retrieve from all series."""
        return {
            "ecu_700": self.retrieve_from_700(query),
            "ecu_800": self.retrieve_from_800(query),
        }


def create_vector_stores(
    docs_path: Path,
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    vector_store_path: Optional[Path] = None,
    force_recreate: bool = False,
) -> ECUVectorStore:
    """
    Create or load vector stores.

    Args:
        docs_path: Path to documents
        embedding_model_name: Embedding model name
        vector_store_path: Path to save/load vector stores
        force_recreate: Force recreation of indices

    Returns:
        ECUVectorStore instance
    """
    vector_store = ECUVectorStore(
        embedding_model_name=embedding_model_name,
        vector_store_path=vector_store_path,
    )

    vector_store.load_or_create(docs_path, force_recreate=force_recreate)

    return vector_store
