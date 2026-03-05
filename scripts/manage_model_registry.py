#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MLflow Model Registry management script.

This script manages the model lifecycle including:
- Registering models
- Transitioning models between stages
- Comparing model versions
- Archiving old models
"""

import sys
from pathlib import Path
from typing import Optional

# Fix Windows encoding
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "replace")

import mlflow
from mlflow.tracking import MlflowClient


def setup_model_registry(
    model_name: str = "ECU-Agent",
    mlflow_tracking_uri: str = "mlruns",
) -> MlflowClient:
    """
    Setup MLflow Model Registry.

    Args:
        model_name: Name of the model in registry
        mlflow_tracking_uri: MLflow tracking URI

    Returns:
        MLflow client
    """
    client = MlflowClient(tracking_uri=mlflow_tracking_uri)

    # Check if model exists
    try:
        client.get_registered_model(model_name)
        print(f"Model '{model_name}' already exists in registry")
    except Exception:
        # Create registered model
        client.create_registered_model(
            name=model_name,
            description="ME Engineering Assistant - ECU Specification Agent",
            tags={
                "project": "bosch-code-challenge",
                "type": "rag-agent",
                "domain": "automotive-ecu",
            }
        )
        print(f"Created new model '{model_name}' in registry")

    return client


def register_model(
    run_id: str,
    model_name: str = "ECU-Agent",
    model_artifact_path: str = "ecu_agent_model",
    mlflow_tracking_uri: str = "mlruns",
) -> str:
    """
    Register a model run to Model Registry.

    Args:
        run_id: MLflow run ID
        model_name: Name of the model in registry
        model_artifact_path: Path to model artifact in run
        mlflow_tracking_uri: MLflow tracking URI

    Returns:
        Model version URI
    """
    client = MlflowClient(tracking_uri=mlflow_tracking_uri)

    # Get run info
    run = client.get_run(run_id)

    # Register model
    model_uri = f"runs:/{run_id}/{model_artifact_path}"
    model_version = mlflow.register_model(
        model_uri=model_uri,
        name=model_name,
        tags={
            "accuracy": f"{run.data.metrics.get('accuracy', 0):.1f}%",
            "avg_response_time": f"{run.data.metrics.get('avg_response_time', 0):.2f}s",
        }
    )

    print(f"\nRegistered model:")
    print(f"  Name: {model_name}")
    print(f"  Version: {model_version.version}")
    print(f"  URI: {model_uri}")
    print(f"\nModel Metrics:")
    print(f"  Accuracy: {run.data.metrics.get('accuracy', 0):.1f}%")
    print(f"  Avg Response Time: {run.data.metrics.get('avg_response_time', 0):.2f}s")
    print(f"  SLA Compliance: {run.data.metrics.get('sla_compliance', 0):.1f}%")

    return f"models:/{model_name}/{model_version.version}"


def transition_model_stage(
    model_name: str,
    version: str,
    stage: str,
    mlflow_tracking_uri: str = "mlruns",
) -> None:
    """
    Transition model version to a new stage.

    Args:
        model_name: Name of the model
        version: Model version
        stage: Target stage (Staging, Production, Archived)
        mlflow_tracking_uri: MLflow tracking URI
    """
    client = MlflowClient(tracking_uri=mlflow_tracking_uri)

    # Archive existing production models
    if stage == "Production":
        for model_version in client.get_latest_versions(model_name, stages=["Production"]):
            if model_version.version != version:
                client.transition_model_version_stage(
                    name=model_name,
                    version=model_version.version,
                    stage="Archived",
                )
                print(f"Archived previous Production version: {model_version.version}")

    # Transition to new stage
    client.transition_model_version_stage(
        name=model_name,
        version=version,
        stage=stage,
        archive_existing_versions=(stage == "Production"),
    )

    print(f"\nTransitioned model:")
    print(f"  Name: {model_name}")
    print(f"  Version: {version}")
    print(f"  Stage: {stage}")


def list_model_versions(
    model_name: str = "ECU-Agent",
    mlflow_tracking_uri: str = "mlruns",
) -> None:
    """
    List all versions of a model.

    Args:
        model_name: Name of the model
        mlflow_tracking_uri: MLflow tracking URI
    """
    client = MlflowClient(tracking_uri=mlflow_tracking_uri)

    print(f"\n{'='*80}")
    print(f"Model Registry: {model_name}")
    print(f"{'='*80}")

    # Get all versions
    versions = client.search_model_versions(f"name='{model_name}'")

    if not versions:
        print("No versions found")
        return

    # Group by stage
    stages = {"Production": [], "Staging": [], "Archived": [], "None": []}

    for version in versions:
        stage = version.current_stage or "None"
        stages[stage].append(version)

    # Print by stage
    for stage_name, stage_versions in stages.items():
        if not stage_versions:
            continue

        print(f"\n{stage_name}:")
        for v in stage_versions:
            run = client.get_run(v.run_id)
            accuracy = run.data.metrics.get("accuracy", 0)
            response_time = run.data.metrics.get("avg_response_time", 0)

            print(f"  Version {v.version}:")
            print(f"    Run ID: {v.run_id}")
            print(f"    Accuracy: {accuracy:.1f}%")
            print(f"    Response Time: {response_time:.2f}s")
            print(f"    Created: {v.creation_timestamp}")


def compare_models(
    model_name: str = "ECU-Agent",
    mlflow_tracking_uri: str = "mlruns",
) -> None:
    """
    Compare all model versions.

    Args:
        model_name: Name of the model
        mlflow_tracking_uri: MLflow tracking URI
    """
    client = MlflowClient(tracking_uri=mlflow_tracking_uri)

    print(f"\n{'='*80}")
    print(f"Model Comparison: {model_name}")
    print(f"{'='*80}\n")

    versions = client.search_model_versions(f"name='{model_name}'")

    if not versions:
        print("No versions found")
        return

    # Print comparison table
    print(f"{'Version':<10} {'Stage':<12} {'Accuracy':<12} {'Response Time':<15}")
    print("-" * 80)

    for v in sorted(versions, key=lambda x: int(x.version), reverse=True):
        run = client.get_run(v.run_id)
        accuracy = run.data.metrics.get("accuracy", 0)
        response_time = run.data.metrics.get("avg_response_time", 0)

        print(f"{v.version:<10} {v.current_stage or 'None':<12} "
              f"{accuracy:>10.1f}%    {response_time:>10.2f}s")


def get_production_model(
    model_name: str = "ECU-Agent",
    mlflow_tracking_uri: str = "mlruns",
) -> Optional[str]:
    """
    Get the current production model URI.

    Args:
        model_name: Name of the model
        mlflow_tracking_uri: MLflow tracking URI

    Returns:
        Model URI or None
    """
    client = MlflowClient(tracking_uri=mlflow_tracking_uri)

    production_versions = client.get_latest_versions(model_name, stages=["Production"])

    if not production_versions:
        print(f"No production model found for '{model_name}'")
        return None

    model_version = production_versions[0]
    model_uri = f"models:/{model_name}/{model_version.version}"

    print(f"Production Model:")
    print(f"  URI: {model_uri}")
    print(f"  Version: {model_version.version}")

    run = client.get_run(model_version.run_id)
    print(f"  Accuracy: {run.data.metrics.get('accuracy', 0):.1f}%")
    print(f"  Response Time: {run.data.metrics.get('avg_response_time', 0):.2f}s")

    return model_uri


def main():
    """Main function for CLI usage."""
    import argparse

    parser = argparse.ArgumentParser(description="Manage MLflow Model Registry")
    parser.add_argument("action", choices=[
        "setup", "register", "transition", "list", "compare", "production"
    ], help="Action to perform")
    parser.add_argument("--run-id", help="MLflow run ID (for register action)")
    parser.add_argument("--version", help="Model version (for transition action)")
    parser.add_argument("--stage", choices=["Staging", "Production", "Archived"],
                       help="Target stage (for transition action)")
    parser.add_argument("--model-name", default="ECU-Agent", help="Model name")
    parser.add_argument("--tracking-uri", default="mlruns", help="MLflow tracking URI")

    args = parser.parse_args()

    # Execute action
    if args.action == "setup":
        setup_model_registry(args.model_name, args.tracking_uri)

    elif args.action == "register":
        if not args.run_id:
            print("Error: --run-id is required for register action")
            sys.exit(1)
        register_model(args.run_id, args.model_name, mlflow_tracking_uri=args.tracking_uri)

    elif args.action == "transition":
        if not args.version or not args.stage:
            print("Error: --version and --stage are required for transition action")
            sys.exit(1)
        transition_model_stage(args.model_name, args.version, args.stage, args.tracking_uri)

    elif args.action == "list":
        list_model_versions(args.model_name, args.tracking_uri)

    elif args.action == "compare":
        compare_models(args.model_name, args.tracking_uri)

    elif args.action == "production":
        get_production_model(args.model_name, args.tracking_uri)


if __name__ == "__main__":
    main()
