"""
MLflow Python model for ECU Agent.

This file is used by MLflow for model serving.
"""

import pickle
from pathlib import Path
import mlflow.pyfunc
import mlflow.models


class ECUAgentModel(mlflow.pyfunc.PythonModel):
    """MLflow PythonModel wrapper for ECU Agent."""

    def load_context(self, context):
        """Load the model artifacts."""
        # Import here to avoid issues during logging
        from me_engineering_assistant.agent.llm import create_llm
        from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
        from me_engineering_assistant.agent.graph import ECUAgent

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


# Register the model for MLflow code-based logging
mlflow.models.set_model(ECUAgentModel())
