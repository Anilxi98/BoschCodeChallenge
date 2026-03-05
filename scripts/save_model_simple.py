#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Simplified MLflow model saving script using pyfunc with custom loader.
"""

import os
import sys
import pickle
import shutil
from pathlib import Path

# Fix Windows encoding
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "replace")
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, "replace")

# Set environment variables
os.environ["DEEPSEEK_API_KEY"] = "sk-d78a18225b78463f8868e299a8c0744d"

import mlflow
import mlflow.pyfunc

from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent
from me_engineering_assistant.utils.config import load_config


class ECUAgentModel(mlflow.pyfunc.PythonModel):
    """MLflow PythonModel wrapper for ECU Agent."""

    def load_context(self, context):
        """Load the model artifacts."""
        # Load configuration
        config_path = Path(context.artifacts["config"])
        with open(config_path, "rb") as f:
            self.config = pickle.load(f)

        # Create vector store
        self.vector_store = create_vector_stores(
            docs_path=self.config.docs_path,
            embedding_model_name=self.config.embedding_model_name,
            vector_store_path=self.config.vector_store_path,
            force_recreate=False,
        )

        # Create retriever
        self.retriever = DocumentRetriever(
            vector_store=self.vector_store,
            top_k=self.config.top_k_retrieval,
        )

        # Create LLM
        self.llm = create_llm(
            provider=self.config.llm_provider,
            model_name=self.config.llm_model_name,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )

        # Create agent
        self.agent = ECUAgent(llm=self.llm, retriever=self.retriever)
        print("✓ Model loaded successfully")

    def predict(self, context, model_input):
        """Generate prediction."""
        # Handle input
        if isinstance(model_input, dict):
            question = model_input.get("question", "")
        elif isinstance(model_input, list) and len(model_input) > 0:
            question = model_input[0].get("question", "")
        else:
            question = str(model_input)

        # Invoke agent
        result = self.agent.invoke(question)

        return {
            "question": result["question"],
            "answer": result["answer"],
        }


def save_model_to_mlflow():
    """Save ECU Agent model to MLflow."""
    print("=" * 80)
    print("Saving ECU Agent to MLflow")
    print("=" * 80)

    # Setup MLflow
    mlflow.set_tracking_uri("mlruns")
    mlflow.set_experiment("ECU-Model")

    # Load configuration
    config = load_config()

    # Create artifacts directory
    artifacts_dir = Path("ecu_agent_artifacts")
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    # Save configuration
    config_path = artifacts_dir / "config.pkl"
    with open(config_path, "wb") as f:
        pickle.dump(config, f)
    print(f"✓ Config saved to {config_path}")

    # Log model to MLflow
    print("\nLogging model to MLflow...")

    model_info = mlflow.pyfunc.log_model(
        artifact_path="ecu_agent_model",
        python_model=ECUAgentModel(),
        artifacts={"config": str(config_path)},
        pip_requirements=[
            "langchain>=0.1.0",
            "langchain-community>=0.0.20",
            "langgraph>=0.20",
            "mlflow>=2.10.0",
            "faiss-cpu>=1.7.4",
            "sentence-transformers>=2.3.0",
            "transformers>=4.36.0",
            "torch>=2.1.0",
            "pydantic>=2.5.0",
        ],
        input_example={"question": "What is the max temperature?"},
    )

    run_id = mlflow.active_run().info.run_id
    model_uri = f"runs:/{run_id}/ecu_agent_model"

    print(f"\n" + "="*80)
    print("MODEL SAVED SUCCESSFULLY!")
    print("="*80)
    print(f"Run ID: {run_id}")
    print(f"Model URI: {model_uri}")
    print(f"\nNext steps:")
    print(f"1. Serve the model:")
    print(f"   mlflow models serve -m \"{model_uri}\" -p 5001 --env-manager local")
    print(f"2. Test the API:")
    print(f"   curl -X POST http://localhost:5001/invocations \\")
    print(f"     -H 'Content-Type: application/json' \\")
    print(f"     -d '{{\"question\": \"What is the max temperature?\"}}'")

    return model_uri


if __name__ == "__main__":
    try:
        save_model_to_mlflow()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
