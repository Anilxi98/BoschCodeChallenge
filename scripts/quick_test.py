"""
Quick test script to verify basic functionality without downloading LLM.
"""

import time
from pathlib import Path
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.utils.config import load_config


def test_retrieval():
    """Test document retrieval."""
    print("=" * 60)
    print("TEST 1: Document Retrieval")
    print("=" * 60)

    config = load_config()
    vector_store = create_vector_stores(
        docs_path=config.docs_path,
        embedding_model_name=config.embedding_model_name,
        vector_store_path=config.vector_store_path,
        force_recreate=False,
    )

    retriever = DocumentRetriever(vector_store, top_k=2)

    # Test queries from the test questions
    test_queries = [
        ("ECU-700", "maximum operating temperature"),
        ("ECU-800", "RAM memory"),
        ("ECU-800", "NPU AI capabilities"),
    ]

    for series, query in test_queries:
        print(f"\nQuery: '{query}' (from {series})")
        start = time.time()

        if series == "ECU-700":
            docs = retriever.retrieve_from_700(query)
        else:
            docs = retriever.retrieve_from_800(query)

        elapsed = time.time() - start

        print(f"  Retrieved {len(docs)} documents in {elapsed:.3f}s")
        for doc in docs:
            model = doc.metadata.get("model", "unknown")
            content = doc.page_content[:80].replace("\n", " ")
            print(f"    [{model}] {content}...")

    print("\n[PASS] Retrieval test passed!")


def test_tools():
    """Test LangChain tools creation."""
    print("\n" + "=" * 60)
    print("TEST 2: LangChain Tools")
    print("=" * 60)

    from me_engineering_assistant.agent.tools import create_tools

    vector_store = create_vector_stores(
        docs_path=Path("docs"),
        force_recreate=False,
    )
    retriever = DocumentRetriever(vector_store)

    tools = create_tools(retriever)

    print(f"\nCreated {len(tools)} tools:")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description[:60]}...")

    # Test tool invocation
    print("\nTesting tool invocation:")
    result_700 = tools[0].invoke({"query": "temperature"})
    print(f"  ECU-700 tool returned {len(result_700)} characters")

    result_800 = tools[1].invoke({"query": "RAM"})
    print(f"  ECU-800 tool returned {len(result_800)} characters")

    print("\n[PASS] Tools test passed!")


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("ME Engineering Assistant - Quick Test")
    print("=" * 60)
    print("\nThis script tests basic functionality without LLM.")
    print("It verifies: document loading, vector stores, and retrieval.\n")

    try:
        test_retrieval()
        test_tools()

        print("\n" + "=" * 60)
        print("[SUCCESS] ALL TESTS PASSED!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Test with LLM: python scripts/evaluate.py")
        print("2. Build MLflow model: python scripts/build_and_serve.py")
        print("=" * 60)

    except Exception as e:
        print(f"\n[FAIL] Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
