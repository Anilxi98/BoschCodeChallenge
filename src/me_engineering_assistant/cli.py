"""
CLI for ME Engineering Assistant.
"""

import argparse
from pathlib import Path

from me_engineering_assistant.utils.config import load_config
from me_engineering_assistant.agent.llm import create_llm
from me_engineering_assistant.retrieval.vector_store import create_vector_stores, DocumentRetriever
from me_engineering_assistant.agent.graph import ECUAgent


def interactive_mode(agent: ECUAgent) -> None:
    """Run interactive chat mode."""
    print("ME Engineering Assistant - Interactive Mode")
    print("=" * 60)
    print("Type 'exit' or 'quit' to stop\n")

    while True:
        try:
            question = input("You: ").strip()

            if question.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break

            if not question:
                continue

            print("\nAssistant: ", end="", flush=True)
            result = agent.invoke(question)
            print(result["answer"])
            print()

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="ME Engineering Assistant - ECU Specification Q&A"
    )
    parser.add_argument(
        "mode",
        choices=["interactive", "eval", "build"],
        help="Mode to run: interactive, eval, or build",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to config file",
    )
    parser.add_argument(
        "--question",
        type=str,
        default=None,
        help="Single question to answer",
    )

    args = parser.parse_args()

    # Load config
    config = load_config(args.config)

    # Build components
    print("Initializing...")

    vector_store = create_vector_stores(
        docs_path=config.docs_path,
        embedding_model_name=config.embedding_model_name,
        vector_store_path=config.vector_store_path,
    )

    retriever = DocumentRetriever(
        vector_store=vector_store,
        top_k=config.top_k_retrieval,
    )

    llm = create_llm(
        provider=config.llm_provider,
        model_name=config.llm_model_name,
        temperature=config.temperature,
        max_tokens=config.max_tokens,
    )

    agent = ECUAgent(llm=llm, retriever=retriever)

    print("Ready!\n")

    # Execute based on mode
    if args.mode == "interactive":
        if args.question:
            result = agent.invoke(args.question)
            print(f"Q: {args.question}")
            print(f"A: {result['answer']}")
        else:
            interactive_mode(agent)

    elif args.mode == "eval":
        from scripts.evaluate import main as eval_main
        eval_main()

    elif args.mode == "build":
        from scripts.build_and_serve import main as build_main
        build_main()


if __name__ == "__main__":
    main()
