"""
Test vector store functionality.
"""

from pathlib import Path
import pytest
from me_engineering_assistant.retrieval.vector_store import (
    ECUVectorStore,
    DocumentRetriever,
    create_vector_stores,
)


@pytest.fixture
def temp_vector_store_path(tmp_path):
    """Create a temporary path for vector stores."""
    return tmp_path / "vector_stores"


def test_create_vector_store(temp_vector_store_path):
    """Test creating vector store."""
    vector_store = ECUVectorStore(
        embedding_model_name="sentence-transformers/all-MiniLM-L6-v2",
        vector_store_path=temp_vector_store_path,
    )

    # Load documents
    from me_engineering_assistant.utils.document_loader import load_documents
    docs = load_documents(Path("docs"))

    # Create indices
    stores = vector_store.create_index(docs, save=False)

    assert "ecu_700" in stores or "ecu_800" in stores


def test_retrieve_documents(temp_vector_store_path):
    """Test retrieving documents."""
    vector_store = ECUVectorStore(
        embedding_model_name="sentence-transformers/all-MiniLM-L6-v2",
        vector_store_path=temp_vector_store_path,
    )

    # Create indices
    from me_engineering_assistant.utils.document_loader import load_documents
    docs = load_documents(Path("docs"))
    vector_store.create_index(docs, save=False)

    # Test retrieval
    retriever = DocumentRetriever(vector_store, top_k=2)

    results = retriever.retrieve_from_700("temperature")

    # Should return some results
    assert isinstance(results, list)


def test_create_vector_stores():
    """Test the convenience function."""
    vector_store = create_vector_stores(
        docs_path=Path("docs"),
        force_recreate=False,
    )

    assert vector_store is not None
    assert hasattr(vector_store, "stores")
