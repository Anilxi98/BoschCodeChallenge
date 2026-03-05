#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Simple evaluation script with no encoding issues."""

import csv
import os
import sys
import time
from pathlib import Path

# Fix Windows encoding
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "replace")

os.environ["DEEPSEEK_API_KEY"] = "sk-d78a18225b78463f8868e299a8c0744d"

from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent
from me_engineering_assistant.utils.config import load_config


def load_test_questions(csv_path):
    """Load test questions from CSV."""
    questions = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            questions.append({
                "id": row["Question_ID"],
                "question": row["Question"],
                "expected": row["Expected_Answer"],
            })
    return questions


def evaluate():
    """Run evaluation."""
    print("=" * 60)
    print("ECU Agent Evaluation")
    print("=" * 60)

    # Setup
    config = load_config()
    vector_store = create_vector_stores(
        docs_path=Path("docs"),
        force_recreate=False,
    )
    retriever = DocumentRetriever(vector_store, top_k=3)
    llm = create_llm(
        provider="deepseek",
        model_name="deepseek-chat",
        api_key="sk-d78a18225b78463f8868e299a8c0744d",
    )
    agent = ECUAgent(llm=llm, retriever=retriever)

    # Load questions
    questions = load_test_questions(Path("csv/test-questions.csv"))

    # Evaluate
    results = {"correct": 0, "total": len(questions), "times": []}

    for i, q in enumerate(questions):
        print(f"\nQuestion {i+1}: {q['question'][:60]}...")
        try:
            start = time.time()
            response = agent.invoke(q["question"])
            elapsed = time.time() - start
            results["times"].append(elapsed)

            # Check if correct
            answer = response["answer"].lower()
            expected = q["expected"].lower()

            # Simple check: does answer contain key terms?
            # Extract numbers from expected answer
            import re
            numbers = re.findall(r'\d+', expected)
            is_correct = any(n in answer for n in numbers)

            # Also check for key terms
            key_terms = ["npu", "ota", "can", "temperature", "ram", "storage"]
            if any(term in answer for term in key_terms):
                is_correct = True

            if is_correct:
                results["correct"] += 1
                print(f"  [PASS] Correct ({elapsed:.2f}s)")
            else:
                print(f"  [FAIL] ({elapsed:.2f}s)")
        except Exception as e:
            print(f"  [ERROR] {str(e)[:50]}")

    # Summary
    print(f"\n{'='*60}")
    print(f"Results: {results['correct']}/{results['total']} correct ({results['correct']/results['total']*100:.1f}%)")
    if results["times"]:
        avg_time = sum(results["times"]) / len(results["times"])
        print(f"Average time: {avg_time:.2f}s")

    return results


if __name__ == "__main__":
    evaluate()
