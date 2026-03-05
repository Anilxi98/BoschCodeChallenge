#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Local API server for ECU Agent.

This script starts a Flask API server locally with correct paths.
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from flask import Flask, request, jsonify
from flask_cors import CORS

from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent
from me_engineering_assistant.utils.config import load_config

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Global agent instance
agent = None


def get_agent():
    """Get or create agent instance."""
    global agent
    if agent is None:
        print("Initializing ECU Agent...")

        # Load configuration
        config = load_config()

        # Create vector stores - use local paths
        print("Loading vector stores...")
        print(f"  Docs path: {config.docs_path}")
        print(f"  Vector store path: {config.vector_store_path}")

        vector_store = create_vector_stores(
            docs_path=config.docs_path,
            embedding_model_name=config.embedding_model_name,
            vector_store_path=config.vector_store_path,
            force_recreate=False,
        )

        # Create retriever
        retriever = DocumentRetriever(
            vector_store=vector_store,
            top_k=config.top_k_retrieval,
        )

        # Create LLM
        print(f"Creating LLM ({config.llm_model_name})...")
        llm = create_llm(
            provider=config.llm_provider,
            model_name=config.llm_model_name,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )

        # Create agent
        agent = ECUAgent(llm=llm, retriever=retriever)
        print("Agent initialized successfully!")

    return agent


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "ECU Engineering Assistant",
        "version": "1.0.0"
    })


@app.route("/invocations", methods=["POST"])
def invoke():
    """Main prediction endpoint (MLflow compatible)."""
    try:
        # Get request data
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        # Extract question
        if "question" in data:
            question = data["question"]
        elif "questions" in data:
            # Batch processing
            questions = data["questions"]
            question = questions[0] if isinstance(questions, list) and questions else questions
        else:
            return jsonify({"error": "Missing 'question' or 'questions' field"}), 400

        # Get agent and invoke
        ecu_agent = get_agent()
        result = ecu_agent.invoke(str(question))

        return jsonify({
            "question": result["question"],
            "answer": result["answer"],
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/predict", methods=["POST"])
def predict():
    """Alternative prediction endpoint."""
    return invoke()


@app.route("/", methods=["GET"])
def index():
    """Root endpoint."""
    return jsonify({
        "service": "ECU Engineering Assistant",
        "version": "1.0.0",
        "endpoints": {
            "health": "GET /health",
            "predict": "POST /predict or /invocations",
            "example": {
                "question": "What is the maximum temperature of ECU-750?"
            }
        }
    })


def main():
    """Main function to start the server."""
    port = int(os.environ.get("PORT", 5001))
    host = os.environ.get("HOST", "127.0.0.1")  # Default to localhost for security

    print("="*80)
    print("ECU Engineering Assistant - Local API Server")
    print("="*80)
    print(f"\nStarting server on {host}:{port}...")
    print(f"\nAvailable endpoints:")
    print(f"  GET  http://{host}:{port}/health")
    print(f"  POST http://{host}:{port}/invocations")
    print(f"  POST http://{host}:{port}/predict")
    print(f"  GET  http://{host}:{port}/")
    print(f"\nExample usage:")
    print(f"  curl http://{host}:{port}/health")
    print(f"  curl -X POST http://{host}:{port}/invocations -H 'Content-Type: application/json' -d '{{\"question\": \"What is the max temperature of ECU-750?\"}}'")
    print("\n" + "="*80)

    app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    main()
