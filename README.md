# Bosch ME Engineering Assistant

> A production-ready RAG-based AI agent for answering ECU (Electronic Control Unit) specification questions using LangChain and LangGraph.

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- PowerShell (Windows) or Bash (Linux/Mac)
- DEEPSEEK_API_KEY environment variable

### Start the Service

**Windows PowerShell:**
```powershell
# Set API key
$env:DEEPSEEK_API_KEY = "sk-d78a18225b78463f8868e299a8c0744d"

# Start MLflow REST API service
.\start-api.ps1
```

**Linux/Mac:**
```bash
# Set API key
export DEEPSEEK_API_KEY="sk-d78a18225b78463f8868e299a8c0744d"

# Start MLflow REST API service
mlflow models serve -m "runs:/495fe3bdf65c4144826cb6da3592648a/ecu_agent_model" -p 5001 --env-manager local --no-conda
```

### Ask Questions

**Interactive Mode:**
```powershell
.\ask-mlflow.ps1
```

**Single Question:**
```powershell
.\ask-mlflow.ps1 "What is the max temperature of ECU-750?"
```

**Command Line:**
```powershell
Invoke-RestMethod -Uri "http://localhost:5001/invocations" `
  -Method Post `
  -Body '{"instances": [{"question": "What is the max temperature?"}]}' `
  -ContentType "application/json" `
  | Select-Object -ExpandProperty predictions `
  | Select-Object -ExpandProperty answer
```

## 📋 Project Overview

This project is a **Bosch ME Engineering Code Challenge** submission that builds a multi-tool AI agent capable of answering comparative questions about ECU specifications from multiple product documentation sources.

### Key Features

- 🔍 **Multi-Source RAG**: Retrieves information from ECU-700 and ECU-800 series documentation
- 🤖 **LangGraph Agent**: Intelligent agent with automatic tool selection
- 📊 **Cross-Series Comparison**: Compare different ECU models (ECU-750, ECU-850, ECU-850b)
- 🐳 **Docker Support**: Containerized deployment with Docker
- 📈 **MLflow Integration**: Model versioning and REST API serving
- ⚡ **Fast Performance**: <20 seconds response time, 90% accuracy

### Success Criteria

- ✅ **Accuracy**: 90% (9/10 questions correct)
- ✅ **Performance**: <20 seconds per query
- ✅ **Code Quality**: pylint score > 85

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│       MLflow REST API (Port 5001)       │
│  /health  |  /invocations                │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         LangGraph Agent (ECUAgent)       │
│  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │  Agent   │─▶│  Tools   │─▶│  Answer  │ │
│  │  Node    │  │  Node    │  │  Node    │ │
│  └──────────┘  └──────────┘  └─────────┘ │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│        Vector Stores (FAISS)             │
│  ECU-700 (ECU-750)  |  ECU-800 (850/850b) │
└─────────────────────────────────────────┘
```

## 📦 Installation

### From Source

```bash
# Clone the repository
git clone <repository-url>
cd BoschCodeChallenge

# Install dependencies
pip install -r requirements.txt

# Install package
pip install -e .
```

### Using Docker

```bash
# Build Docker image
docker build -f Dockerfile.mlflow -t ecu-agent:latest .

# Run container
docker run -d \
  --name ecu-agent \
  -p 5001:5001 \
  -e DEEPSEEK_API_KEY="your-api-key" \
  ecu-agent:latest
```

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src/me_engineering_assistant --cov-report=html
```

### Evaluate Agent

```bash
# Run evaluation script
python scripts/evaluate.py
```

## 📚 Documentation

Detailed documentation is available in the [docs/](docs/) directory:

- [COMMANDS_REFERENCE.md](docs/COMMANDS_REFERENCE.md) - Command quick reference ⭐
- [PROJECT_PRESENTATION.md](docs/PROJECT_PRESENTATION.md) - Complete project documentation
- [MLFLOW_QUICK_START.md](docs/MLFLOW_QUICK_START.md) - MLflow quick start guide
- [DOCKER_GUIDE.md](docs/DOCKER_GUIDE.md) - Docker deployment guide

## 🔧 Configuration

Configuration is managed via environment variables:

```yaml
# LLM Configuration
llm_provider: deepseek
llm_model_name: deepseek-chat
temperature: 0.1
max_tokens: 2048

# Vector Store Configuration
embedding_model_name: sentence-transformers/all-MiniLM-L6-v2
chunk_size: 512
chunk_overlap: 50
top_k_retrieval: 3
```

## 📊 Evaluation Results

| Metric | Score | Target |
|--------|-------|--------|
| Accuracy | 90% (9/10) | ≥80% |
| Avg Response Time | ~6s | <20s |
| SLA Compliance | 100% | 100% |

### Test Categories

- ✅ **Single-Source Retrieval**: Questions about one ECU model
- ✅ **Cross-Series Comparison**: Compare ECU-750 vs ECU-800 series
- ✅ **Same-Series Comparison**: Compare ECU-850 vs ECU-850b
- ✅ **Feature Availability**: OTA update support, NPU capabilities
- ✅ **Configuration Commands**: NPU enablement commands

## 🛠️ Development

### Project Structure

```
bosch_code_challenge/
├── src/me_engineering_assistant/      # Core package
│   ├── agent/                          # LangGraph agent
│   ├── retrieval/                      # RAG pipeline
│   └── utils/                          # Utilities
├── scripts/                            # Operational scripts
├── tests/                              # Unit tests
├── docs/                               # ECU documentation
├── data/                               # Vector stores
├── mlruns/                             # MLflow runs
├── requirements.txt                     # Dependencies
├── pyproject.toml                       # Package config
└── Dockerfile.mlflow                    # Docker config
```

### Key Scripts

| Script | Purpose |
|--------|---------|
| `start-api.ps1` | Start MLflow REST API |
| `ask-mlflow.ps1` | Interactive Q&A client |
| `test-mlflow-api.ps1` | API test script |
| `scripts/evaluate.py` | Evaluation script |
| `scripts/save_mlflow_model.py` | Save model to MLflow |

## 🐳 Docker Deployment

### Build Image

```bash
docker build -f Dockerfile.mlflow -t ecu-agent:latest .
```

### Run Container

```bash
docker run -d \
  --name ecu-agent \
  --restart unless-stopped \
  -p 5001:5001 \
  -e DEEPSEEK_API_KEY="your-api-key" \
  ecu-agent:latest
```

### Check Status

```bash
# View logs
docker logs -f ecu-agent

# Health check
curl http://localhost:5001/health
```

## 📝 API Usage

### Endpoints

- **GET /health** - Health check
- **POST /invocations** - MLflow prediction endpoint

### Request Format (MLflow 2.0+)

```json
{
  "instances": [
    {
      "question": "Your question here"
    }
  ]
}
```

### Response Format

```json
{
  "predictions": {
    "question": "...",
    "answer": "..."
  }
}
```

## 🎯 Example Questions

**Single-Source:**
- "What is the max temperature of ECU-750?"
- "How much RAM does ECU-850 have?"

**Cross-Series:**
- "Compare ECU-750 and ECU-850"
- "What is the CAN bus speed difference?"

**Configuration:**
- "How do I enable the NPU on ECU-850b?"
- "Does ECU-750 support OTA updates?"

## 🤝 Contributing

This is a coding challenge submission. For questions or issues, please refer to the challenge documentation.

## 📄 License

Proprietary - Bosch ME Engineering Code Challenge Submission

## 👥 Author

Bosch Code Challenge Team

---

**Version**: 1.0.0
**Last Updated**: 2025-03-05
**MLflow Model URI**: `runs:/495fe3bdf65c4144826cb6da3592648a/ecu_agent_model`
