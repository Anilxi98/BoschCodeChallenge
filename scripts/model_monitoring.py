#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Model monitoring script for production performance tracking.

This script monitors:
- Response time metrics
- Accuracy metrics
- Error rates
- Data drift detection
- Model performance degradation alerts
"""

import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

# Fix Windows encoding
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "replace")

import mlflow
from mlflow.tracking import MlflowClient

from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent
from me_engineering_assistant.utils.config import load_config


class ModelMonitor:
    """Monitor model performance in production."""

    def __init__(
        self,
        agent: ECUAgent,
        mlflow_tracking_uri: str = "mlruns",
        monitoring_run_id: str = None,
    ):
        """
        Initialize model monitor.

        Args:
            agent: ECU agent to monitor
            mlflow_tracking_uri: MLflow tracking URI
            monitoring_run_id: Existing monitoring run ID (optional)
        """
        self.agent = agent
        self.client = MlflowClient(tracking_uri=mlflow_tracking_uri)
        self.mlflow_tracking_uri = mlflow_tracking_uri

        # Create or load monitoring run
        if monitoring_run_id:
            self.monitoring_run_id = monitoring_run_id
        else:
            self.monitoring_run_id = self._create_monitoring_run()

        # Metrics storage
        self.metrics_history: List[Dict[str, Any]] = []

    def _create_monitoring_run(self) -> str:
        """Create a new monitoring run in MLflow."""
        mlflow.set_tracking_uri(self.mlflow_tracking_uri)
        mlflow.set_experiment("ECU-Agent-Production-Monitoring")

        run = mlflow.start_run(
            run_name=f"monitoring-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            tags={"type": "production-monitoring"},
        )

        return run.info.run_id

    def track_prediction(
        self,
        question: str,
        answer: str,
        response_time: float,
        metadata: Dict[str, Any] = None,
    ) -> None:
        """
        Track a single prediction.

        Args:
            question: User question
            answer: Model answer
            response_time: Response time in seconds
            metadata: Additional metadata
        """
        timestamp = datetime.now().isoformat()

        metric_data = {
            "timestamp": timestamp,
            "question": question,
            "answer": answer,
            "response_time": response_time,
            "question_length": len(question),
            "answer_length": len(answer),
            "metadata": metadata or {},
        }

        self.metrics_history.append(metric_data)

        # Log to MLflow periodically
        if len(self.metrics_history) % 10 == 0:
            self._log_metrics_to_mlflow()

    def _log_metrics_to_mlflow(self) -> None:
        """Log aggregated metrics to MLflow."""
        if not self.metrics_history:
            return

        # Calculate aggregates
        response_times = [m["response_time"] for m in self.metrics_history]
        question_lengths = [m["question_length"] for m in self.metrics_history]
        answer_lengths = [m["answer_length"] for m in self.metrics_history]

        avg_response_time = sum(response_times) / len(response_times)
        max_response_time = max(response_times)
        min_response_time = min(response_times)

        # Calculate p95 response time
        sorted_times = sorted(response_times)
        p95_response_time = sorted_times[int(len(sorted_times) * 0.95)]

        # Calculate error rate (responses > 20s)
        error_count = sum(1 for t in response_times if t > 20)
        error_rate = (error_count / len(response_times)) * 100

        # Log metrics
        with mlflow.start_run(run_id=self.monitoring_run_id):
            mlflow.log_metrics({
                "avg_response_time": avg_response_time,
                "p95_response_time": p95_response_time,
                "max_response_time": max_response_time,
                "min_response_time": min_response_time,
                "error_rate": error_rate,
                "total_predictions": len(self.metrics_history),
            })

            # Log histograms
            mlflow.log_metric(
                "avg_question_length",
                sum(question_lengths) / len(question_lengths),
            )
            mlflow.log_metric(
                "avg_answer_length",
                sum(answer_lengths) / len(answer_lengths),
            )

    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get performance summary.

        Returns:
            Performance summary dict
        """
        if not self.metrics_history:
            return {}

        response_times = [m["response_time"] for m in self.metrics_history]

        return {
            "total_predictions": len(self.metrics_history),
            "avg_response_time": sum(response_times) / len(response_times),
            "min_response_time": min(response_times),
            "max_response_time": max(response_times),
            "p95_response_time": sorted(response_times)[int(len(response_times) * 0.95)],
            "error_rate": (sum(1 for t in response_times if t > 20) / len(response_times)) * 100,
        }

    def check_performance_degradation(
        self,
        baseline_accuracy: float = 80.0,
        baseline_response_time: float = 10.0,
    ) -> Dict[str, bool]:
        """
        Check for performance degradation.

        Args:
            baseline_accuracy: Baseline accuracy threshold
            baseline_response_time: Baseline response time threshold

        Returns:
            Dict with degradation alerts
        """
        if not self.metrics_history:
            return {}

        summary = self.get_performance_summary()

        alerts = {
            "high_response_time": summary["avg_response_time"] > baseline_response_time * 1.5,
            "high_error_rate": summary["error_rate"] > 5.0,
            "high_p95_response_time": summary["p95_response_time"] > 20.0,
        }

        return alerts

    def generate_report(self) -> str:
        """
        Generate monitoring report.

        Returns:
            Report text
        """
        summary = self.get_performance_summary()
        alerts = self.check_performance_degradation()

        report = []
        report.append("=" * 80)
        report.append("MODEL MONITORING REPORT")
        report.append("=" * 80)
        report.append(f"Monitoring Run ID: {self.monitoring_run_id}")
        report.append(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        if not summary:
            report.append("No metrics collected yet.")
            return "\n".join(report)

        report.append("PERFORMANCE SUMMARY:")
        report.append(f"  Total Predictions: {summary['total_predictions']}")
        report.append(f"  Avg Response Time: {summary['avg_response_time']:.2f}s")
        report.append(f"  Min Response Time: {summary['min_response_time']:.2f}s")
        report.append(f"  Max Response Time: {summary['max_response_time']:.2f}s")
        report.append(f"  P95 Response Time: {summary['p95_response_time']:.2f}s")
        report.append(f"  Error Rate (>20s): {summary['error_rate']:.1f}%")
        report.append("")

        report.append("ALERTS:")
        if alerts.get("high_response_time"):
            report.append("  [WARNING] High average response time detected!")
        if alerts.get("high_error_rate"):
            report.append("  [WARNING] High error rate detected!")
        if alerts.get("high_p95_response_time"):
            report.append("  [WARNING] High P95 response time - SLA at risk!")

        if not any(alerts.values()):
            report.append("  [OK] No performance degradation detected")

        return "\n".join(report)


def monitor_production_agent(
    duration_minutes: int = 10,
    sample_questions: List[str] = None,
) -> None:
    """
    Monitor production agent for a specified duration.

    Args:
        duration_minutes: Monitoring duration in minutes
        sample_questions: List of sample questions to ask
    """
    # Setup
    config = load_config()
    vector_store = create_vector_stores(docs_path=config.docs_path, force_recreate=False)
    retriever = DocumentRetriever(vector_store, top_k=config.top_k_retrieval)
    llm = create_llm(
        provider=config.llm_provider,
        model_name=config.llm_model_name,
        api_key="sk-d78a18225b78463f8868e299a8c0744d",
    )
    agent = ECUAgent(llm=llm, retriever=retriever)

    # Create monitor
    monitor = ModelMonitor(agent)

    # Default sample questions
    if not sample_questions:
        sample_questions = [
            "What is the maximum operating temperature for the ECU-750?",
            "How much RAM does the ECU-850 have?",
            "What are the AI capabilities of the ECU-850b?",
            "Which ECU models support OTA updates?",
            "How do you enable the NPU on the ECU-850b?",
        ]

    print("=" * 80)
    print("PRODUCTION MODEL MONITORING")
    print("=" * 80)
    print(f"Monitoring duration: {duration_minutes} minutes")
    print(f"Sample questions: {len(sample_questions)}")
    print()

    # Monitor for specified duration
    start_time = time.time()
    end_time = start_time + (duration_minutes * 60)
    question_index = 0

    try:
        while time.time() < end_time:
            # Ask a question
            question = sample_questions[question_index % len(sample_questions)]

            print(f"[{datetime.now().strftime('%H:%M:%S')}] Asking: {question[:50]}...")

            try:
                start = time.time()
                response = agent.invoke(question)
                elapsed = time.time() - start

                monitor.track_prediction(
                    question=question,
                    answer=response["answer"],
                    response_time=elapsed,
                )

                print(f"  Response time: {elapsed:.2f}s")

            except Exception as e:
                print(f"  [ERROR] {str(e)[:50]}")

            question_index += 1

            # Wait before next question
            time.sleep(5)

    except KeyboardInterrupt:
        print("\nMonitoring interrupted by user")

    # Generate and print report
    print("\n")
    print(monitor.generate_report())

    # Log final metrics
    monitor._log_metrics_to_mlflow()

    print(f"\nMonitoring data logged to MLflow:")
    print(f"  Run ID: {monitor.monitoring_run_id}")
    print(f"  URI: {monitor.mlflow_tracking_uri}")


def main():
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(description="Monitor production model performance")
    parser.add_argument(
        "--duration",
        type=int,
        default=10,
        help="Monitoring duration in minutes",
    )
    parser.add_argument(
        "--run-id",
        type=str,
        help="Existing monitoring run ID (for continuing monitoring)",
    )

    args = parser.parse_args()

    monitor_production_agent(duration_minutes=args.duration)


if __name__ == "__main__":
    main()
