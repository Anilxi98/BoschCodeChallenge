# Interactive Q&A for ECU Engineering Assistant (MLflow REST API)
# Usage:
#   .\ask-mlflow.ps1                    # Interactive mode
#   .\ask-mlflow.ps1 "your question"    # Single question mode

param(
    [Parameter(Position=0)]
    [string]$Question
)

$apiUrl = "http://127.0.0.1:5001"

function Ask-Question {
    param([string]$q)

    Write-Host "Thinking..." -ForegroundColor Yellow

    try {
        $body = @{
            instances = @(
                @{
                    question = $q
                }
            )
        } | ConvertTo-Json -Depth 3

        $response = Invoke-RestMethod -Uri "$apiUrl/invocations" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 120

        return $response.predictions.answer
    } catch {
        return "Error: $($_.Exception.Message)"
    }
}

# Single question mode
if ($Question) {
    Write-Host "Q: $Question" -ForegroundColor Cyan
    $answer = Ask-Question -q $Question
    Write-Host "A: $answer" -ForegroundColor White
    exit
}

# Interactive mode
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "ECU Engineering Assistant - Interactive Q&A (MLflow REST API)" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Commands:" -ForegroundColor Yellow
Write-Host "  Type your question and press Enter" -ForegroundColor White
Write-Host "  Type 'exit' or 'quit' to exit" -ForegroundColor White
Write-Host "  Type 'help' to show this message" -ForegroundColor White
Write-Host ""

while ($true) {
    Write-Host "Question: " -NoNewline -ForegroundColor Green
    $input = Read-Host

    if ([string]::IsNullOrWhiteSpace($input)) {
        continue
    }

    if ($input -eq "exit" -or $input -eq "quit") {
        Write-Host "Goodbye!" -ForegroundColor Cyan
        break
    }

    if ($input -eq "help") {
        Write-Host ""
        Write-Host "Example questions:" -ForegroundColor Yellow
        Write-Host "  - What is the max temperature of ECU-750?" -ForegroundColor White
        Write-Host "  - How much RAM does ECU-850 have?" -ForegroundColor White
        Write-Host "  - Compare ECU-850 and ECU-850b" -ForegroundColor White
        Write-Host "  - Does ECU-750 support OTA updates?" -ForegroundColor White
        Write-Host ""
        continue
    }

    $answer = Ask-Question -q $input
    Write-Host ""
    Write-Host $answer -ForegroundColor White
    Write-Host ""
}
