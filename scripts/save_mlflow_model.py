#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Save ECU Agent model to MLflow using code-based approach.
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

from me_engineering_assistant.utils.config import load_config


def save_model():
    """Save ECU Agent model to MLflow using code-based approach."""
    print("=" * 80)
    print("Saving ECU Agent to MLflow (Code-Based Approach)")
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

    # Log model to MLflow using code path
    print("\nLogging model to MLflow...")

    # Get absolute path to model file
    model_file = Path(__file__).parent.parent / "src" / "me_engineering_assistant" / "mlflow_ecu_model.py"

    # Log model within an active run
    with mlflow.start_run() as run:
        model_info = mlflow.pyfunc.log_model(
            artifact_path="ecu_agent_model",
            python_model=str(model_file),
            artifacts={"config": str(config_path)},
            code_paths=[str(model_file.parent)],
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

        run_id = run.info.run_id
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
    print(f"   Invoke-RestMethod -Uri http://localhost:5001/invocations \\")
    print(f"     -Method Post -Body '{{\"question\": \"What is the max temperature?\"}}' \\")
    print(f"     -ContentType \"application/json\"")

    return model_uri


if __name__ == "__main__":
    try:
        save_model()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
