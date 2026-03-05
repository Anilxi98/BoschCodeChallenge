"""
MLflow model wrapper for ECU Agent.
"""

import pickle
from pathlib import Path
from typing import Any

import mlflow
from mlflow.pyfunc import PythonModel

from me_engineering_assistant.agent.graph import ECUAgent
from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import (
    DocumentRetriever,
    ECUVectorStore,
)
from me_engineering_assistant.utils.config import Config


class ECUAgentModel(PythonModel):
    """MLflow Python model wrapper for ECU Agent."""

    def __init__(self):
        """Initialize the model."""
        super().__init__()
        self.agent: ECUAgent = None
        self.config: Config = None

    def load_context(self, context: Any) -> None:
        """
        Load the model and artifacts.

        Args:
            context: MLflow context containing artifacts
        """
        artifacts = context.artifacts

        # Load configuration
        config_path = Path(artifacts.get("config.pkl", "config.pkl"))
        with open(config_path, "rb") as f:
            self.config = pickle.load(f)

        # Load vector store
        vector_store_path = Path(artifacts.get("vector_store", str(self.config.vector_store_path)))
        self.vector_store = ECUVectorStore(
            embedding_model_name=self.config.embedding_model_name,
            vector_store_path=vector_store_path,
        )

        # Load indices
        self.vector_store.load_or_create(
            docs_path=self.config.docs_path,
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

    def predict(
        self,
        context: Any,
        model_input: Any,
    ) -> Any:
        """
        Generate predictions.

        Args:
            context: MLflow context
            model_input: Input data with "question" key

        Returns:
            Dictionary with answer
        """
        # Handle different input formats
        if isinstance(model_input, dict):
            if "question" in model_input:
                question = model_input["question"]
            elif "questions" in model_input:
                # Batch processing
                questions = model_input["questions"]
                if isinstance(questions, list):
                    question = questions[0] if questions else ""
                else:
                    question = questions
            else:
                raise ValueError("Input must contain 'question' or 'questions' key")
        else:
            # Assume pandas DataFrame or similar
            question = model_input.iloc[0]["question"] if hasattr(model_input, "iloc") else str(model_input)

        # Invoke agent
        result = self.agent.invoke(str(question))

        return {
            "question": result["question"],
            "answer": result["answer"],
        }


def save_model(
    agent: ECUAgent,
    config: Config,
    model_path: str = "ecu_agent_model",
    mlflow_tracking_uri: str = "mlruns",
) -> str:
    """
    Save the agent as an MLflow model.

    Args:
        agent: ECU agent instance
        config: Configuration
        model_path: Path to save the model
        mlflow_tracking_uri: MLflow tracking URI

    Returns:
        Model URI
    """
    # Set MLflow tracking
    mlflow.set_tracking_uri(mlflow_tracking_uri)

    # Create artifacts directory
    artifacts_dir = Path(model_path) / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    # Save configuration
    config_path = artifacts_dir / "config.pkl"
    with open(config_path, "wb") as f:
        pickle.dump(config, f)

    # Log model
    with mlflow.start_run():
        mlflow.pyfunc.log_model(
            artifact_path=model_path,
            python_model=ECUAgentModel(),
            artifacts={"config.pkl": str(config_path)},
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
            ],
        )

        run_id = mlflow.active_run().info.run_id

    return f"runs:/{run_id}/{model_path}"


def load_model(model_uri: str) -> ECUAgentModel:
    """
    Load a saved MLflow model.

    Args:
        model_uri: MLflow model URI

    Returns:
        Loaded model
    """
    return mlflow.pyfunc.load_model(model_uri)
