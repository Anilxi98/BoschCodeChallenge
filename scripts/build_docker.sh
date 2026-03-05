#!/bin/bash
# Docker Build Script for ECU Agent

set -e

echo "=========================================="
echo "ECU Agent - Docker Build Script"
echo "=========================================="
echo ""

# Configuration
IMAGE_NAME="ecu-agent"
IMAGE_TAG="latest"
REGISTRY=${REGISTRY:-""}

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running!"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Build arguments
DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY:-"sk-d78a18225b78463f8868e299a8c0744d"}

echo "Building Docker image..."
echo "  Image: ${IMAGE_NAME}:${IMAGE_TAG}"
echo "  DeepSeek API Key: ${DEEPSEEK_API_KEY:0:10}..."
echo ""

# Build image
docker build \
  --build-arg DEEPSEEK_API_KEY="${DEEPSEEK_API_KEY}" \
  -t ${IMAGE_NAME}:${IMAGE_TAG} \
  -f Dockerfile \
  . || {
    echo "❌ Docker build failed!"
    exit 1
  }

echo ""
echo "✅ Docker image built successfully!"
echo ""

# Get image size
IMAGE_SIZE=$(docker images ${IMAGE_NAME}:${IMAGE_TAG} --format "{{.Size}}")
echo "📊 Image Information:"
echo "  Name: ${IMAGE_NAME}:${IMAGE_TAG}"
echo "  Size: ${IMAGE_SIZE}"
echo ""

# Test image
echo "🧪 Running quick test..."
docker run --rm \
  -e DEEPSEEK_API_KEY="${DEEPSEEK_API_KEY}" \
  ${IMAGE_NAME}:${IMAGE_TAG} \
  python -c "from me_engineering_assistant.agent.llm import create_llm; print('✅ Import test passed')"

echo ""
echo "=========================================="
echo "Build completed successfully!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Run container:"
echo "   docker run -d -p 5001:5001 -e DEEPSEEK_API_KEY=your_key ${IMAGE_NAME}:${IMAGE_TAG}"
echo ""
echo "2. Test API:"
echo "   curl -X POST http://localhost:5001/invocations -H 'Content-Type: application/json' -d '{\"question\": \"What is the max temperature?\"}'"
echo ""
echo "3. View logs:"
echo "   docker logs -f <container_id>"
echo ""

# Tag for registry if specified
if [ -n "$REGISTRY" ]; then
    echo "Tagging for registry: ${REGISTRY}"
    docker tag ${IMAGE_NAME}:${IMAGE_TAG} ${REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}
    echo "Push with: docker push ${REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}"
fi
