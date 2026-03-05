"""
Test document loading and chunking.
"""

from pathlib import Path
from me_engineering_assistant.utils.document_loader import load_documents, prepare_for_embedding


def test_load_documents():
    """Test loading documents from directory."""
    docs = load_documents(Path("docs"))

    # Should have two series
    assert "ecu_700" in docs
    assert "ecu_800" in docs

    # Should have loaded documents
    assert len(docs["ecu_700"]) > 0
    assert len(docs["ecu_800"]) > 0


def test_document_metadata():
    """Test that documents have correct metadata."""
    docs = load_documents(Path("docs"))

    # Check ECU-700 metadata
    ecu_700_docs = docs["ecu_700"]
    if ecu_700_docs:
        doc = ecu_700_docs[0]
        assert "source" in doc.metadata
        assert "series" in doc.metadata
        assert doc.metadata["series"] == "700"
        assert doc.metadata["model"] == "ECU-750"

    # Check ECU-800 metadata
    ecu_800_docs = docs["ecu_800"]
    if ecu_800_docs:
        doc = ecu_800_docs[0]
        assert "source" in doc.metadata
        assert "series" in doc.metadata
        assert doc.metadata["series"] == "800"
        assert doc.metadata["model"] in ["ECU-850", "ECU-850b"]


def test_prepare_for_embedding():
    """Test preparing documents for embedding."""
    docs = load_documents(Path("docs"))

    chunks = prepare_for_embedding(docs["ecu_700"], "ecu_700")

    assert len(chunks) > 0
    assert all(chunk.series == "ecu_700" for chunk in chunks)
