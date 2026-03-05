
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
