"""
Script to build and serve the MLflow model.
"""

import mlflow
from pathlib import Path

from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent
from me_engineering_assistant.utils.config import load_config
from me_engineering_assistant.mlflow.model import save_model


def main():
    """Build and save the MLflow model."""
    print("ME Engineering Assistant - Model Build Script")
    print("="*80)

    # Load configuration
    config = load_config()

    # Set MLflow tracking
    mlflow.set_tracking_uri(config.mlflow_tracking_uri)
    mlflow.set_experiment(config.mlflow_experiment_name)

    print(f"MLflow Tracking URI: {config.mlflow_tracking_uri}")
    print(f"Experiment: {config.mlflow_experiment_name}")

    # Create components
    print("\nBuilding model components...")

    # Create vector stores
    print("1. Creating vector stores...")
    vector_store = create_vector_stores(
        docs_path=config.docs_path,
        embedding_model_name=config.embedding_model_name,
        vector_store_path=config.vector_store_path,
        force_recreate=False,
    )

    # Create retriever
    print("2. Creating retriever...")
    retriever = DocumentRetriever(
        vector_store=vector_store,
        top_k=config.top_k_retrieval,
    )

    # Create LLM
    print(f"3. Creating LLM ({config.llm_model_name})...")
    llm = create_llm(
        provider=config.llm_provider,
        model_name=config.llm_model_name,
        temperature=config.temperature,
        max_tokens=config.max_tokens,
    )

    # Create agent
    print("4. Creating agent...")
    agent = ECUAgent(llm=llm, retriever=retriever)

    # Save model
    print("\nSaving model to MLflow...")
    model_uri = save_model(
        agent=agent,
        config=config,
        model_path="ecu_agent_model",
        mlflow_tracking_uri=config.mlflow_tracking_uri,
    )

    print(f"\n✓ Model saved successfully!")
    print(f"  Model URI: {model_uri}")
    print(f"\nTo serve the model, run:")
    print(f"  mlflow models serve -m {model_uri} -p 5001")


if __name__ == "__main__":
    main()
