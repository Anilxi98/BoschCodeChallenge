# Simple PowerShell Test Script
# Usage: .\test-simple.ps1

$apiUrl = "http://127.0.0.1:5001"

Write-Host "Testing ECU Agent API..." -ForegroundColor Cyan
Write-Host ""

# Test health
Write-Host "1. Health Check..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$apiUrl/health" -Method Get -TimeoutSec 5
    Write-Host "   Status: $($response.status)" -ForegroundColor Green
} catch {
    Write-Host "   ERROR: Service not running!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please start service first: .\start-api.ps1" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "2. Test Question..." -ForegroundColor Yellow
try {
    $body = @{
        question = "What is the max temperature?"
    } | ConvertTo-Json

    $response = Invoke-RestMethod -Uri "$apiUrl/invocations" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 60

    Write-Host "   Question: $($response.question)" -ForegroundColor Green
    Write-Host "   Answer: $($response.answer)" -ForegroundColor White
} catch {
    Write-Host "   ERROR: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "Test Complete!" -ForegroundColor Green
