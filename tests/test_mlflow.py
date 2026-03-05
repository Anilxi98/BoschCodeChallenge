"""
Test MLflow model wrapper.
"""

from pathlib import Path
from unittest.mock import Mock, patch
from me_engineering_assistant.mlflow.model import ECUAgentModel
from me_engineering_assistant.utils.config import Config


def test_ecu_agent_model_init():
    """Test model initialization."""
    model = ECUAgentModel()

    assert model.agent is None
    assert model.config is None


def test_ecu_agent_model_load_context():
    """Test loading context."""
    model = ECUAgentModel()

    # Create a mock context
    mock_context = Mock()
    mock_context.artifacts = {"config.pkl": "test.pkl"}

    # This would normally load a pickled config
    # For now, just test the method exists
    assert hasattr(model, "load_context")


def test_ecu_agent_model_predict():
    """Test prediction."""
    model = ECUAgentModel()

    # Create a mock agent
    mock_agent = Mock()
    mock_agent.invoke.return_value = {
        "question": "Test question",
        "answer": "Test answer",
    }
    model.agent = mock_agent

    # Test prediction
    result = model.predict(None, {"question": "Test question"})

    assert result["question"] == "Test question"
    assert result["answer"] == "Test answer"
