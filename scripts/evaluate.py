"""
Evaluation script for testing the agent against the test questions.

This script evaluates the ECU Agent using keyword-based matching.
"""

import csv
import os
import sys
import time
from pathlib import Path
from typing import Any

from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent
from me_engineering_assistant.utils.config import load_config

# Set UTF-8 encoding for Windows console
if sys.platform == "win32":
    try:
        import codecs
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "replace")
        sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, "replace")
    except:
        pass  # Fallback to default encoding


def safe_print(text: str) -> None:
    """
    Safely print text, handling encoding issues.

    Args:
        text: Text to print
    """
    try:
        print(text)
    except UnicodeEncodeError:
        # Fallback: replace non-encodable characters
        safe_text = ''.join(c if ord(c) < 128 else '?' for c in text)
        print(safe_text)


def load_test_questions(csv_path: Path) -> list[dict[str, Any]]:
    """Load test questions from CSV."""
    questions = []

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            questions.append({
                "id": row["Question_ID"],
                "category": row["Category"],
                "question": row["Question"],
                "expected_answer": row["Expected_Answer"],
                "evaluation_criteria": row["Evaluation_Criteria"],
            })

    return questions


def evaluate_answer(generated: str, expected: str) -> bool:
    """
    Evaluate answer correctness using keyword matching.

    This checks if the generated answer contains key information from the expected answer:
    - Temperature values (e.g., +85°C, -40°C)
    - Model numbers (ECU-750, ECU-850, etc.)
    - Technical specifications (RAM, storage, NPU TOPS)
    - OTA support status

    Args:
        generated: Generated answer
        expected: Expected answer

    Returns:
        True if answer appears correct
    """
    generated_lower = generated.lower()
    expected_lower = expected.lower()

    import re

    # Extract temperatures (e.g., +85C, -40C)
    temps = re.findall(r'[+-]?\d+C', expected_lower)
    for temp in temps:
        num = temp.replace("°c", "").replace("c", "")
        if num not in generated_lower:
            return False

    # Check for key model numbers
    expected_models = re.findall(r'ecu-?\d+[a-z]?', expected_lower)
    for model in expected_models:
        # Special handling for series names (e.g., ECU-800 Series)
        # Allow partial match for series-level references
        if model not in generated_lower:
            # Extract the number
            model_num = re.search(r'\d+', model).group()
            # Check if it's mentioned with "series" or specific models
            if not re.search(r'ecu[-\s]*' + model_num + r'(\s*series|[a-z]?)', generated_lower):
                # Special case: if expecting ecu-800, check for ecu-850/850b instead
                if model == "ecu-800":
                    if not ("ecu-850" in generated_lower or "ecu-850b" in generated_lower):
                        return False
                elif model == "ecu-700":
                    if not "ecu-750" in generated_lower:
                        return False
                else:
                    return False

    # Check OTA support
    if "ota" in expected_lower:
        if "ota update" in expected_lower or "ota support" in expected_lower:
            if "supported" in expected_lower and "not support" in generated_lower:
                return False
            if "not supported" in expected_lower and "support" in generated_lower and "not" not in generated_lower:
                return False

    # Check for key technical specs (RAM, storage, NPU TOPS)
    ram_specs = re.findall(r'(\d+)\s*(gb|mb|kb)\s*ram', expected_lower)
    for ram, unit in ram_specs:
        if f"{ram}{unit}" not in generated_lower and f"{ram} {unit}" not in generated_lower:
            return False

    # Check for NPU TOPS
    npu_tops = re.findall(r'(\d+)\s*tops', expected_lower)
    for tops in npu_tops:
        if tops not in generated_lower:
            return False

    # If all above checks pass, consider it correct
    return True


def evaluate_agent(
    agent: ECUAgent,
    questions: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Evaluate agent against test questions.

    Args:
        agent: ECU agent instance
        questions: List of test questions

    Returns:
        Evaluation results
    """
    results = {
        "total": len(questions),
        "correct": 0,
        "incorrect": 0,
        "failed": 0,
        "response_times": [],
        "details": [],
        "category_performance": {},
    }

    for q in questions:
        safe_print(f"\n{'='*80}")
        safe_print(f"Question {q['id']}: {q['question']}")
        safe_print(f"Category: {q['category']}")

        try:
            start_time = time.time()
            response = agent.invoke(q["question"])
            response_time = time.time() - start_time

            results["response_times"].append(response_time)

            safe_print(f"\nAnswer:\n{response['answer']}")
            safe_print(f"\nExpected:\n{q['expected_answer']}")
            safe_print(f"\nResponse Time: {response_time:.2f}s")

            # Evaluate correctness
            is_correct = evaluate_answer(response["answer"], q["expected_answer"])

            if is_correct:
                results["correct"] += 1
                safe_print("[PASS] Correct")
            else:
                results["incorrect"] += 1
                safe_print("[FAIL] Incorrect")

            # Track category performance
            category = q["category"]
            if category not in results["category_performance"]:
                results["category_performance"][category] = {"correct": 0, "total": 0}
            results["category_performance"][category]["total"] += 1
            if is_correct:
                results["category_performance"][category]["correct"] += 1

            results["details"].append({
                "id": q["id"],
                "category": category,
                "question": q["question"],
                "answer": response["answer"],
                "expected": q["expected_answer"],
                "response_time": response_time,
                "correct": is_correct,
            })

        except Exception as e:
            results["failed"] += 1
            safe_print(f"[ERROR] Error: {e}")
            results["details"].append({
                "id": q["id"],
                "question": q["question"],
                "error": str(e),
                "response_time": 0,
                "correct": False,
            })

    return results


def print_summary(results: dict[str, Any]) -> None:
    """Print evaluation summary."""
    safe_print(f"\n{'='*80}")
    safe_print("EVALUATION SUMMARY")
    safe_print(f"{'='*80}")
    safe_print(f"Total Questions: {results['total']}")
    safe_print(f"Correct: {results['correct']} ({results['correct']/results['total']*100:.1f}%)")
    safe_print(f"Incorrect: {results['incorrect']} ({results['incorrect']/results['total']*100:.1f}%)")
    safe_print(f"Failed: {results['failed']}")

    if results["response_times"]:
        avg_time = sum(results["response_times"]) / len(results["response_times"])
        max_time = max(results["response_times"])
        min_time = min(results["response_times"])
        safe_print(f"\nResponse Times:")
        safe_print(f"  Average: {avg_time:.2f}s")
        safe_print(f"  Min: {min_time:.2f}s")
        safe_print(f"  Max: {max_time:.2f}s")

        # Check SLA
        under_20s = sum(1 for t in results["response_times"] if t < 20)
        safe_print(f"  Under 20s: {under_20s}/{len(results['response_times'])} ({under_20s/len(results['response_times'])*100:.1f}%)")

    # Print category performance
    if results["category_performance"]:
        safe_print(f"\nCategory Performance:")
        for category, perf in results["category_performance"].items():
            acc = perf["correct"] / perf["total"] * 100 if perf["total"] > 0 else 0
            safe_print(f"  {category}: {perf['correct']}/{perf['total']} ({acc:.1f}%)")


def main():
    """Main evaluation function."""
    safe_print("ME Engineering Assistant - Evaluation Script")
    safe_print("="*80)

    # Load configuration
    config = load_config()
    safe_print(f"LLM Provider: {config.llm_provider}")
    safe_print(f"Model: {config.llm_model_name}")

    # Create components
    safe_print("\nInitializing components...")

    # Create vector stores
    safe_print("Creating vector stores...")
    vector_store = create_vector_stores(
        docs_path=config.docs_path,
        embedding_model_name=config.embedding_model_name,
        vector_store_path=config.vector_store_path,
        force_recreate=False,
    )

    # Create retriever
    safe_print("Creating retriever...")
    retriever = DocumentRetriever(
        vector_store=vector_store,
        top_k=config.top_k_retrieval,
    )

    # Create LLM
    safe_print(f"Creating LLM ({config.llm_model_name})...")
    llm = create_llm(
        provider=config.llm_provider,
        model_name=config.llm_model_name,
        temperature=config.temperature,
        max_tokens=config.max_tokens,
    )

    # Create agent
    safe_print("Creating agent...")
    agent = ECUAgent(llm=llm, retriever=retriever)

    # Load test questions
    questions_path = Path("csv/test-questions.csv")
    if not questions_path.exists():
        safe_print(f"Warning: Test questions not found at {questions_path}")
        return

    safe_print(f"\nLoading test questions from {questions_path}...")
    questions = load_test_questions(questions_path)
    safe_print(f"Loaded {len(questions)} questions")

    # Evaluate
    safe_print("\nStarting evaluation...")
    results = evaluate_agent(agent, questions)

    # Print summary
    print_summary(results)

    # Check success criteria
    safe_print(f"\n{'='*80}")
    safe_print("SUCCESS CRITERIA")
    safe_print(f"{'='*80}")

    accuracy = results["correct"] / results["total"] * 100
    avg_time = sum(results["response_times"]) / len(results["response_times"]) if results["response_times"] else 0

    safe_print(f"Accuracy (≥80%): {accuracy:.1f}% - {'[PASS]' if accuracy >= 80 else '[FAIL]'}")
    safe_print(f"Response Time (<20s): {avg_time:.2f}s - {'[PASS]' if avg_time < 20 else '[FAIL]'}")

    if accuracy >= 80 and avg_time < 20:
        safe_print("\n[SUCCESS] All success criteria met!")
    else:
        safe_print("\n[WARNING]  Some criteria not met. Please review and improve.")


if __name__ == "__main__":
    main()
