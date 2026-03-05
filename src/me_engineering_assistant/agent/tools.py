"""
LangChain tools for ECU agent.
"""

from typing import List

from langchain_core.tools import tool

from me_engineering_assistant.retrieval.vector_store import DocumentRetriever


def create_tools(retriever: DocumentRetriever) -> List:
    """
    Create LangChain tools for the agent.

    Args:
        retriever: Document retriever instance

    Returns:
        List of LangChain tools
    """

    @tool
    def search_ecu_700(query: str) -> str:
        """
        Search for information in the ECU-700 Series documentation.

        Use this tool when the question is specifically about:
        - ECU-750 model
        - Legacy ECU series
        - 700-series specifications

        Args:
            query: The search query

        Returns:
            Relevant information from ECU-700 documentation
        """
        docs = retriever.retrieve_from_700(query)

        if not docs:
            return "No relevant information found in ECU-700 documentation."

        # Format results with clear structure
        results = []
        for doc in docs:
            source = doc.metadata.get("source", "unknown")
            model = doc.metadata.get("model", "unknown")
            content = doc.page_content

            # Add clear header and content
            formatted = f"""=== DOCUMENT: {source} ===
Model: {model}

{content}

=== END OF DOCUMENT ==="""
            results.append(formatted)

        return "\n\n".join(results)

    @tool
    def search_ecu_800(query: str) -> str:
        """
        Search for information in the ECU-800 Series documentation.

        Use this tool when the question is about:
        - ECU-850 model
        - ECU-850b model (AI Enhanced)
        - Next-generation ECU series
        - 800-series specifications
        - NPU, AI capabilities
        - OTA updates

        Args:
            query: The search query

        Returns:
            Relevant information from ECU-800 documentation
        """
        docs = retriever.retrieve_from_800(query)

        if not docs:
            return "No relevant information found in ECU-800 documentation."

        # Format results with clear structure
        results = []
        for doc in docs:
            source = doc.metadata.get("source", "unknown")
            model = doc.metadata.get("model", "unknown")
            content = doc.page_content

            # Add clear header and content
            formatted = f"""=== DOCUMENT: {source} ===
Model: {model}

{content}

=== END OF DOCUMENT ==="""
            results.append(formatted)

        return "\n\n".join(results)

    return [search_ecu_700, search_ecu_800]
