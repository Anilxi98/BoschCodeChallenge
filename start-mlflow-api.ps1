# Start MLflow REST API Server
# Usage: .\start-mlflow-api.ps1

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "ECU Engineering Assistant - MLflow REST API" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Set environment variables
$env:DEEPSEEK_API_KEY = "sk-d78a18225b78463f8868e299a8c0744d"

# Model URI from the saved model
$MODEL_URI = "runs:/495fe3bdf65c4144826cb6da3592648a/ecu_agent_model"
$PORT = 5001

Write-Host "Starting MLflow REST API server..." -ForegroundColor Yellow
Write-Host "Model URI: $MODEL_URI" -ForegroundColor White
Write-Host "Port: $PORT" -ForegroundColor White
Write-Host "API URL: http://127.0.0.1:$PORT" -ForegroundColor White
Write-Host ""
Write-Host "Endpoints:" -ForegroundColor Green
Write-Host "  - Health Check:  GET  http://127.0.0.1:$PORT/health" -ForegroundColor White
Write-Host "  - Invocations:   POST http://127.0.0.1:$PORT/invocations" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Start MLflow model server
mlflow models serve -m $MODEL_URI -p $PORT --env-manager local
