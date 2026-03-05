#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test MLflow REST API for ECU Agent.

This script tests the ECU Agent served via MLflow REST API.
"""

import json
import sys
import time
from typing import Any

import requests


def test_rest_api(
    base_url: str = "http://localhost:5001/invocations",
    questions: list[str] = None,
) -> None:
    """
    Test ECU Agent REST API.

    Args:
        base_url: MLflow server URL
        questions: List of questions to ask
    """
    if questions is None:
        questions = [
            "What is the maximum operating temperature for the ECU-750?",
            "How much RAM does the ECU-850 have?",
            "What are the AI capabilities of the ECU-850b?",
            "Which ECU models support OTA updates?",
        ]

    print("=" * 80)
    print("ECU Agent REST API Test")
    print("=" * 80)
    print(f"Server URL: {base_url}")
    print(f"Questions: {len(questions)}")
    print()

    # Check if server is running
    try:
        response = requests.get(base_url.replace("/invocations", "/health"), timeout=5)
        print(f"[OK] Server is running")
    except Exception as e:
        print(f"[WARNING] Could not check server health: {e}")
        print("Attempting to send requests anyway...")

    # Test each question
    results = []

    for i, question in enumerate(questions, 1):
        print(f"\nQuestion {i}: {question[:60]}...")
        print("-" * 80)

        try:
            start_time = time.time()

            # Prepare request
            payload = {"question": question}
            headers = {"Content-Type": "application/json"}

            # Send POST request
            response = requests.post(
                base_url,
                headers=headers,
                json=payload,
                timeout=60,
            )

            elapsed = time.time() - start_time

            # Check response
            if response.status_code == 200:
                result = response.json()
                answer = result.get("answer", "No answer")

                print(f"Status: ✅ SUCCESS (HTTP {response.status_code})")
                print(f"Response Time: {elapsed:.2f}s")
                print(f"\nAnswer:")
                print(f"  {answer[:200]}...")

                results.append({
                    "question": question,
                    "answer": answer,
                    "response_time": elapsed,
                    "status": "success",
                })
            else:
                print(f"Status: ❌ FAILED (HTTP {response.status_code})")
                print(f"Error: {response.text}")

                results.append({
                    "question": question,
                    "error": response.text,
                    "response_time": elapsed,
                    "status": "failed",
                })

        except requests.exceptions.Timeout:
            print(f"Status: ❌ TIMEOUT (>60s)")
            results.append({
                "question": question,
                "error": "Request timeout",
                "response_time": 60,
                "status": "timeout",
            })

        except requests.exceptions.ConnectionError:
            print(f"Status: ❌ CONNECTION ERROR")
            print(f"Error: Could not connect to {base_url}")
            print(f"Please make sure the server is running:")
            print(f"  mlflow models serve -m <model_uri> -p 5001")
            results.append({
                "question": question,
                "error": "Connection error",
                "response_time": 0,
                "status": "connection_error",
            })
            break

        except Exception as e:
            print(f"Status: ❌ ERROR")
            print(f"Error: {str(e)}")
            results.append({
                "question": question,
                "error": str(e),
                "response_time": 0,
                "status": "error",
            })

    # Print summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)

    if not results:
        print("No results to display")
        return

    successful = sum(1 for r in results if r["status"] == "success")
    failed = len(results) - successful

    print(f"Total Questions: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")

    if successful > 0:
        response_times = [r["response_time"] for r in results if r["status"] == "success"]
        avg_time = sum(response_times) / len(response_times)
        max_time = max(response_times)
        min_time = min(response_times)

        print(f"\nResponse Times:")
        print(f"  Average: {avg_time:.2f}s")
        print(f"  Min: {min_time:.2f}s")
        print(f"  Max: {max_time:.2f}s")

    # Save results to file
    results_path = "api_test_results.json"
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nResults saved to: {results_path}")

    if successful == len(results):
        print("\n✅ All tests passed!")
    else:
        print(f"\n⚠️  {failed} test(s) failed")


def test_single_question(
    question: str,
    base_url: str = "http://localhost:5001/invocations",
) -> None:
    """
    Test a single question.

    Args:
        question: Question to ask
        base_url: MLflow server URL
    """
    print(f"Asking: {question}")
    print("-" * 80)

    try:
        start_time = time.time()

        payload = {"question": question}
        headers = {"Content-Type": "application/json"}

        response = requests.post(
            base_url,
            headers=headers,
            json=payload,
            timeout=60,
        )

        elapsed = time.time() - start_time

        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success ({elapsed:.2f}s)")
            print(f"\nAnswer:")
            print(result.get("answer", "No answer"))
        else:
            print(f"❌ Failed (HTTP {response.status_code})")
            print(f"Error: {response.text}")

    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(description="Test ECU Agent REST API")
    parser.add_argument(
        "--url",
        type=str,
        default="http://localhost:5001/invocations",
        help="MLflow server URL",
    )
    parser.add_argument(
        "--question",
        type=str,
        help="Single question to test",
    )
    parser.add_argument(
        "--questions",
        type=str,
        nargs="+",
        help="Multiple questions to test",
    )

    args = parser.parse_args()

    if args.question:
        test_single_question(args.question, args.url)
    elif args.questions:
        test_rest_api(args.url, args.questions)
    else:
        test_rest_api(args.url)


if __name__ == "__main__":
    main()
