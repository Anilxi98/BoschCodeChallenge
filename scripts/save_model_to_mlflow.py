#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Save ECU Agent model to MLflow for REST API serving.

This script saves the agent as an MLflow PyFunc model that can be served
via REST API using `mlflow models serve`.
"""

import os
import sys
import pickle
from pathlib import Path

# Fix Windows encoding
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "replace")

# Set environment variables
os.environ["DEEPSEEK_API_KEY"] = "sk-d78a18225b78463f8868e299a8c0744d"

import mlflow
import mlflow.pyfunc

from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent
from me_engineering_assistant.utils.config import load_config
from me_engineering_assistant.mlflow.model import ECUAgentModel


def save_agent_to_mlflow(
    model_name: str = "ecu_agent_model",
    mlflow_tracking_uri: str = "mlruns",
) -> str:
    """
    Save ECU Agent to MLflow as a PyFunc model.

    Args:
        model_name: Name for the model artifact
        mlflow_tracking_uri: MLflow tracking URI

    Returns:
        Model URI (e.g., "runs:/<run_id>/ecu_agent_model")
    """
    print("=" * 80)
    print("Saving ECU Agent to MLflow")
    print("=" * 80)

    # Setup MLflow
    mlflow.set_tracking_uri(mlflow_tracking_uri)
    mlflow.set_experiment("ECU-Agent-Model-Saving")

    # Load configuration
    config = load_config()
    print(f"\nConfiguration:")
    print(f"  LLM Provider: {config.llm_provider}")
    print(f"  Model: {config.llm_model_name}")

    # Create components
    print("\nInitializing agent...")
    vector_store = create_vector_stores(
        docs_path=config.docs_path,
        force_recreate=False,
    )
    retriever = DocumentRetriever(vector_store, top_k=config.top_k_retrieval)
    llm = create_llm(
        provider=config.llm_provider,
        model_name=config.llm_model_name,
        api_key="sk-d78a18225b78463f8868e299a8c0744d",
    )
    agent = ECUAgent(llm=llm, retriever=retriever)
    print("Agent initialized successfully")

    # Create artifacts directory
    artifacts_dir = Path("model_artifacts")
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    # Save configuration
    config_path = artifacts_dir / "config.pkl"
    with open(config_path, "wb") as f:
        pickle.dump(config, f)

    # Copy vector store paths (we'll use the existing path)
    print(f"\nVector store path: {config.vector_store_path}")

    # Save model to MLflow
    print("\nSaving model to MLflow...")
    with mlflow.start_run():
        # Log parameters
        mlflow.log_params({
            "llm_provider": config.llm_provider,
            "llm_model": config.llm_model_name,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "embedding_model": config.embedding_model_name,
            "top_k_retrieval": config.top_k_retrieval,
            "docs_path": str(config.docs_path),
            "vector_store_path": str(config.vector_store_path),
        })

        # Log the model
        model_info = mlflow.pyfunc.log_model(
            artifact_path=model_name,
            python_model=ECUAgentModel(),
            artifacts={
                "config.pkl": str(config_path),
                "vector_store": str(config.vector_store_path),
            },
            pip_requirements=[
                "langchain>=0.1.0",
                "langchain-community>=0.0.20",
                "langgraph>=0.0.20",
                "mlflow>=2.10.0",
                "faiss-cpu>=1.7.4",
                "sentence-transformers>=2.3.0",
                "transformers>=4.36.0",
                "torch>=2.1.0",
                "accelerate>=0.25.0",
                "pydantic>=2.5.0",
                "langchain-openai>=0.1.0",
            ],
            input_example={"question": "What is the max temperature of ECU-750?"},
        )

        run_id = mlflow.active_run().info.run_id
        model_uri = f"runs:/{run_id}/{model_name}"

        print(f"\n{'='*80}")
        print("MODEL SAVED SUCCESSFULLY")
        print(f"{'='*80}")
        print(f"Run ID: {run_id}")
        print(f"Model URI: {model_uri}")
        print(f"Model path: {model_info.model_path}")
        print()
        print("Next steps:")
        print(f"1. View in MLflow UI: mlflow ui (then http://localhost:5000)")
        print(f"2. Serve the model:")
        print(f"   mlflow models serve -m \"{model_uri}\" -p 5001")
        print(f"3. Test the API:")
        print(f"   curl -X POST http://localhost:5001/invocations \\")
        print(f"     -H 'Content-Type: application/json' \\")
        print(f"     -d '{{\"question\": \"What is the max temperature of ECU-750?\"}}'")
        print()
        print("Or use the test script:")
        print(f"   python scripts/test_rest_api.py --run-id {run_id}")

    return model_uri


def main():
    """Main function."""
    save_agent_to_mlflow()


if __name__ == "__main__":
    main()
