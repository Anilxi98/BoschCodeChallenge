"""
Document loading and chunking utilities.
"""

from pathlib import Path
from typing import List

from langchain_core.documents import Document as LangchainDocument
from langchain_text_splitters import MarkdownHeaderTextSplitter
from pydantic import BaseModel


class DocumentChunk(BaseModel):
    """A chunk of document text."""

    content: str
    metadata: dict
    source: str
    chunk_id: str


def load_documents(
    docs_path: Path,
    chunk_size: int = 512,  # Reserved for future chunking strategy
    chunk_overlap: int = 50,  # Reserved for future chunking strategy
) -> dict[str, List[LangchainDocument]]:
    """
    Load and split markdown documents.

    Args:
        docs_path: Path to documents directory
        chunk_size: Maximum chunk size in characters
        chunk_overlap: Overlap between chunks

    Returns:
        Dictionary with document series as keys and list of Documents as values
        Example: {"ecu_700": [...], "ecu_800": [...]}
    """
    docs_path = Path(docs_path)

    # Map documents to their series
    document_files = {
        "ecu_700": docs_path / "ECU-700_Series_Manual.md",
        "ecu_800_base": docs_path / "ECU-800_Series_Base.md",
        "ecu_800_plus": docs_path / "ECU-800_Series_Plus.md",
    }

    # Markdown headers to split on
    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3"),
        ("####", "Header 4"),
    ]

    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False,
    )

    result = {
        "ecu_700": [],
        "ecu_800": [],  # Combines base and plus
    }

    # Load ECU-700 document
    if document_files["ecu_700"].exists():
        with open(document_files["ecu_700"], "r", encoding="utf-8") as f:
            content = f.read()

        docs = markdown_splitter.split_text(content)
        # Add metadata
        for doc in docs:
            doc.metadata["source"] = "ECU-700_Series_Manual.md"
            doc.metadata["series"] = "700"
            doc.metadata["model"] = "ECU-750"

        result["ecu_700"] = docs

    # Load ECU-800 documents (combine base and plus)
    ecu_800_docs = []
    for doc_name in ["ecu_800_base", "ecu_800_plus"]:
        doc_path = document_files[doc_name]
        if doc_path.exists():
            with open(doc_path, "r", encoding="utf-8") as f:
                content = f.read()

            docs = markdown_splitter.split_text(content)
            # Add metadata
            model = "ECU-850" if doc_name == "ecu_800_base" else "ECU-850b"
            for doc in docs:
                doc.metadata["source"] = doc_path.name
                doc.metadata["series"] = "800"
                doc.metadata["model"] = model

            ecu_800_docs.extend(docs)

    result["ecu_800"] = ecu_800_docs

    return result


def prepare_for_embedding(documents: List[LangchainDocument], series: str) -> List[DocumentChunk]:
    """
    Prepare documents for embedding.

    Args:
        documents: List of Langchain Documents
        series: Document series (ecu_700 or ecu_800)

    Returns:
        List of DocumentChunk objects
    """
    chunks = []
    for i, doc in enumerate(documents):
        chunk = DocumentChunk(
            content=doc.page_content,
            metadata=doc.metadata,
            source=doc.metadata.get("source", "unknown"),
            chunk_id=f"{series}_{i}",
        )
        chunks.append(chunk)

    return chunks
