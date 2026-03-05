#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Simplified MLflow model saving script using code-based logging.
"""

import os
import sys
import pickle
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


def save_model_code_based():
    """Save model using code-based approach."""
    print("=" * 80)
    print("Saving ECU Agent to MLflow (Code-Based)")
    print("=" * 80)

    # Setup MLflow
    mlflow.set_tracking_uri("mlruns")
    mlflow.set_experiment("ECU-Model")

    # Load configuration
    config = load_config()

    # Create artifacts directory
    model_path = "ecu_agent_model"
    artifacts_dir = Path(model_path) / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    # Save configuration
    config_path = artifacts_dir / "config.pkl"
    with open(config_path, "wb") as f:
        pickle.dump(config, f)

    # Save model code
    model_code_path = artifacts_dir / "model.py"
    model_code = '''
"""MLflow model code for ECU Agent."""

import pickle
from pathlib import Path

from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent


class Model:
    def __init__(self):
        self.agent = None
        self.config = None

    def load(self):
        """Load model from artifacts."""
        # Load config
        config_path = Path("artifacts/config.pkl")
        with open(config_path, "rb") as f:
            self.config = pickle.load(f)

        # Create vector store
        vector_store = create_vector_stores(
            docs_path=self.config.docs_path,
            embedding_model_name=self.config.embedding_model_name,
            vector_store_path=self.config.vector_store_path,
            force_recreate=False,
        )

        # Create retriever
        retriever = DocumentRetriever(
            vector_store=vector_store,
            top_k=self.config.top_k_retrieval,
        )

        # Create LLM
        llm = create_llm(
            provider=self.config.llm_provider,
            model_name=self.config.llm_model_name,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )

        # Create agent
        self.agent = ECUAgent(llm=llm, retriever=retriever)

    def predict(self, context, model_input):
        """Generate prediction."""
        # Ensure model is loaded
        if self.agent is None:
            self.load()

        # Handle input
        if isinstance(model_input, dict):
            question = model_input.get("question", "")
        else:
            question = str(model_input)

        # Invoke agent
        result = self.agent.invoke(question)

        return {
            "question": result["question"],
            "answer": result["answer"],
        }
'''

    with open(model_code_path, "w", encoding="utf-8") as f:
        f.write(model_code)

    # Log model to MLflow
    print("\nLogging model to MLflow...")

    with mlflow.start_run():
        mlflow.pyfunc.log_model(
            artifact_path=model_path,
            python_model=f"artifacts.model:Model",
            artifacts={"config.pkl": str(config_path)},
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
            code_paths=[f"{model_path}/artifacts/model.py"],
            input_example={"question": "What is the max temperature?"},
        )

        run_id = mlflow.active_run().info.run_id
        model_uri = f"runs:/{run_id}/{model_path}"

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
        save_model_code_based()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
