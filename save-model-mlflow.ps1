# Save Model to MLflow for REST API Serving
# Usage: .\save-model-mlflow.ps1

Write-Host "Saving ECU Agent to MLflow..." -ForegroundColor Cyan
Write-Host ""

# Set environment variables
$env:DEEPSEEK_API_KEY = "sk-d78a18225b78463f8868e299a8c0744d"

# Run Python script
python scripts/save_model_to_mlflow.py
