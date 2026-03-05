# Test MLflow REST API
# Usage: .\test-mlflow-api.ps1

$apiUrl = "http://127.0.0.1:5001"
$ErrorActionPreference = "Stop"

Write-Host "Testing MLflow REST API..." -ForegroundColor Cyan
Write-Host ""

# Test health
Write-Host "1. Health Check..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$apiUrl/health" -Method Get -TimeoutSec 10
    Write-Host "   Status: SUCCESS" -ForegroundColor Green
} catch {
    Write-Host "   ERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please start MLflow server first:" -ForegroundColor Yellow
    Write-Host "  mlflow models serve -m 'runs:/495fe3bdf65c4144826cb6da3592648a/ecu_agent_model' -p 5001 --env-manager local --no-conda" -ForegroundColor White
    exit 1
}

Write-Host ""
Write-Host "2. Test Question..." -ForegroundColor Yellow
try {
    # MLflow 2.0+ requires specific input format
    $body = @{
        instances = @(
            @{
                question = "What is the max temperature?"
            }
        )
    } | ConvertTo-Json -Depth 3

    Write-Host "   Sending request..." -ForegroundColor Gray
    $response = Invoke-RestMethod -Uri "$apiUrl/invocations" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 120

    # MLflow wraps response in "predictions" key
    $predictions = $response.predictions

    Write-Host "   Question: What is the max temperature?" -ForegroundColor Green
    Write-Host "   Answer: $($predictions.answer)" -ForegroundColor White
} catch {
    Write-Host "   ERROR: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ErrorDetails) {
        Write-Host "   Details: $($_.ErrorDetails.Message)" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Test Complete!" -ForegroundColor Green
