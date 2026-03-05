"""
演示：我的 quick_test 只做了功能性测试，没有验证准确性。

这个脚本展示如何真正评估 RAG 的检索质量。
"""

from pathlib import Path
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever


def check_retrieval_accuracy(question: str, series: str, expected_keywords: list) -> dict:
    """
    检查检索质量：检索到的文档是否包含期望的关键词。

    Args:
        question: 测试问题
        series: 文档系列 (ecu_700 或 ecu_800)
        expected_keywords: 期望在答案中出现的关键词

    Returns:
        包含评估结果的字典
    """
    vector_store = create_vector_stores(docs_path=Path("docs"), force_recreate=False)
    retriever = DocumentRetriever(vector_store, top_k=3)

    # 检索
    if series == "ecu_700":
        docs = retriever.retrieve_from_700(question)
    else:
        docs = retriever.retrieve_from_800(question)

    # 检查每个文档
    results = {
        "question": question,
        "series": series,
        "retrieved_count": len(docs),
        "expected_keywords": expected_keywords,
        "docs_found": [],
        "all_keywords_present": False,
    }

    for i, doc in enumerate(docs):
        doc_content = doc.page_content.lower()
        found_keywords = [kw for kw in expected_keywords if kw.lower() in doc_content]

        results["docs_found"].append({
            "rank": i + 1,
            "model": doc.metadata.get("model", "unknown"),
            "found_keywords": found_keywords,
            "keyword_coverage": f"{len(found_keywords)}/{len(expected_keywords)}",
            "preview": doc.page_content[:100].replace("\n", " "),
        })

    # 检查是否所有关键词都在至少一个文档中
    all_keywords = set()
    for doc_result in results["docs_found"]:
        all_keywords.update(doc_result["found_keywords"])

    results["all_keywords_present"] = len(all_keywords) == len(expected_keywords)

    return results


def print_evaluation_result(result: dict):
    """打印评估结果。"""
    print(f"\n{'='*70}")
    print(f"Question: {result['question']}")
    print(f"Series: {result['series']}")
    print(f"Expected Keywords: {result['expected_keywords']}")
    print(f"{'='*70}")

    print(f"\nRetrieved {result['retrieved_count']} documents:\n")

    for doc in result["docs_found"]:
        print(f"  Rank {doc['rank']} [{doc['model']}]")
        print(f"    Keywords found: {doc['found_keywords']} ({doc['keyword_coverage']})")
        print(f"    Preview: {doc['preview']}...")
        print()

    # 判断
    if result["all_keywords_present"]:
        print("✓ PASS: All expected keywords found in retrieved documents")
    else:
        print("✗ FAIL: Some expected keywords missing")
        found = set()
        for doc in result["docs_found"]:
            found.update(doc["found_keywords"])
        missing = set(result["expected_keywords"]) - found
        print(f"  Missing keywords: {missing}")


def main():
    """运行检索质量评估。"""
    print("\n" + "="*70)
    print("RAG Retrieval Quality Evaluation")
    print("="*70)
    print("\nThis is a PROPER evaluation of retrieval quality.")
    print("Unlike quick_test.py, this checks if the RIGHT documents are retrieved.\n")

    # 测试用例（来自 csv/test-questions.csv）
    test_cases = [
        {
            "id": 1,
            "question": "What is the maximum operating temperature for the ECU-750?",
            "series": "ecu_700",
            "expected_keywords": ["+85°C", "85", "temperature"],
        },
        {
            "id": 2,
            "question": "How much RAM does the ECU-850 have?",
            "series": "ecu_800",
            "expected_keywords": ["2 GB", "2GB", "LPDDR4"],
        },
        {
            "id": 3,
            "question": "What are the AI capabilities of the ECU-850b?",
            "series": "ecu_800",
            "expected_keywords": ["NPU", "5 TOPS", "AI"],
        },
    ]

    results = []

    for test_case in test_cases:
        result = check_retrieval_accuracy(
            test_case["question"],
            test_case["series"],
            test_case["expected_keywords"],
        )
        results.append(result)
        print_evaluation_result(result)

    # 总结
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)

    passed = sum(1 for r in results if r["all_keywords_present"])
    total = len(results)

    print(f"\nRetrieval Quality: {passed}/{total} tests passed ({passed/total*100:.1f}%)")

    if passed == total:
        print("\n✓ All retrieval tests passed!")
    else:
        print(f"\n⚠ {total - passed} test(s) failed. The RAG system may need tuning.")

    print("\nNote: This only tests RETRIEVAL quality.")
    print("For end-to-end evaluation, we need to test the LLM's answers too.")
    print("="*70)


if __name__ == "__main__":
    main()
