"""
Test agent functionality.
"""

from pathlib import Path
from unittest.mock import Mock, MagicMock
from me_engineering_assistant.agent.graph import ECUAgent, create_agent_graph
from me_engineering_assistant.agent.tools import create_tools
from me_engineering_assistant.retrieval.vector_store import DocumentRetriever


@pytest.fixture
def mock_retriever():
    """Create a mock retriever."""
    retriever = Mock(spec=DocumentRetriever)
    retriever.retrieve_from_700.return_value = []
    retriever.retrieve_from_800.return_value = []
    return retriever


@pytest.fixture
def mock_llm():
    """Create a mock LLM."""
    llm = Mock()
    llm.invoke.return_value = MagicMock(
        content="Test answer",
        tool_calls=None,
    )
    return llm


def test_create_tools(mock_retriever):
    """Test creating LangChain tools."""
    tools = create_tools(mock_retriever)

    assert len(tools) == 2
    assert tools[0].name == "search_ecu_700"
    assert tools[1].name == "search_ecu_800"


def test_agent_creation(mock_llm, mock_retriever):
    """Test creating an agent."""
    agent = ECUAgent(llm=mock_llm, retriever=mock_retriever)

    assert agent.llm == mock_llm
    assert agent.retriever == mock_retriever
    assert len(agent.tools) == 2
    assert agent.graph is not None


def test_agent_invoke(mock_llm, mock_retriever):
    """Test invoking the agent."""
    # Mock the LLM response
    mock_llm.invoke.return_value = MagicMock(
        content="The ECU-750 has a maximum operating temperature of +85°C.",
        tool_calls=None,
    )

    agent = ECUAgent(llm=mock_llm, retriever=mock_retriever)

    result = agent.invoke("What is the maximum operating temperature for the ECU-750?")

    assert "answer" in result
    assert result["question"] == "What is the maximum operating temperature for the ECU-750?"


def test_create_agent_graph(mock_llm, mock_retriever):
    """Test the convenience function for creating agents."""
    agent = create_agent_graph(llm=mock_llm, retriever=mock_retriever)

    assert isinstance(agent, ECUAgent)
