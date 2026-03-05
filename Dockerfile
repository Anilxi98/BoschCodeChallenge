# Optimized Dockerfile for ME Engineering Assistant (ECU Agent)
# Using Python 3.11-slim for better stability and availability

FROM python:3.11-slim

WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY} \
    PYTHONPATH=/app/src \
    HF_HOME=/root/.cache/huggingface

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy requirements
COPY requirements.txt .
COPY pyproject.toml .

# Upgrade pip and install dependencies
RUN pip install --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ /app/src/
COPY docs/ /app/docs/

# Install package
RUN pip install -e .

# Create necessary directories
RUN mkdir -p data/vector_stores mlruns logs

# Create startup script
RUN echo '#!/bin/bash\n\
set -e\n\
echo "========================================="\n\
echo "ECU Agent - Starting..."\n\
echo "========================================="\n\
echo "DeepSeek API Key: ${DEEPSEEK_API_KEY:0:10}..."\n\
echo ""\n\
# Check if vector store exists\n\
if [ ! -d "data/vector_stores" ] || [ -z "$(ls -A data/vector_stores 2>/dev/null)" ]; then\n\
    echo "Creating vector store..."\n\
    python -c "\n\
from pathlib import Path\n\
from me_engineering_assistant.retrieval.vector_store import create_vector_stores\n\
vs = create_vector_stores(docs_path=Path('"'"'docs'"'"'), force_recreate=False)\n\
print('"'"'Vector store created successfully!'"'"')\n\
" 2>/dev/null || echo "Note: Vector store creation will happen on first request"\n\
fi\n\
echo ""\n\
echo "Starting server on port 5001..."\n\
exec "$@"\n\
' > /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Expose port
EXPOSE 5001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:5001/health || exit 1

# Set entrypoint and default command
ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["mlflow", "models", "serve", "-m", "model", "-p", "5001", "--host", "0.0.0.0", "--workers", "1"]
