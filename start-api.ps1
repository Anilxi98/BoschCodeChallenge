# Windows PowerShell 启动脚本 - ECU Engineering Assistant API
# 使用方法：在 PowerShell 中运行 .\start-api.ps1

Write-Host "="*80 -ForegroundColor Cyan
Write-Host "ECU Engineering Assistant - API 启动脚本" -ForegroundColor Cyan
Write-Host "="*80 -ForegroundColor Cyan
Write-Host ""

# 检查 Python 是否安装
Write-Host "检查 Python 环境..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python 已安装: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python 未安装或不在 PATH 中" -ForegroundColor Red
    Write-Host "请先安装 Python: https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# 切换到项目目录
$projectPath = "C:\Users\张子川\PycharmProjects\BoschCodeChallenge"
Write-Host "切换到项目目录: $projectPath" -ForegroundColor Yellow
Set-Location $projectPath

# 检查虚拟环境
Write-Host "检查虚拟环境..." -ForegroundColor Yellow
if (Test-Path "venv")) {
    Write-Host "✓ 发现虚拟环境，正在激活..." -ForegroundColor Green
    & .\venv\Scripts\Activate.ps1
} else {
    Write-Host "未发现虚拟环境，使用系统 Python" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "启动 MLflow REST API 服务..." -ForegroundColor Yellow
Write-Host "Model URI: runs:/495fe3bdf65c4144826cb6da3592648a/ecu_agent_model" -ForegroundColor White
Write-Host "服务地址: http://127.0.0.1:5001" -ForegroundColor Cyan
Write-Host ""
Write-Host "端点:" -ForegroundColor Green
Write-Host "  - Health Check:  GET  http://127.0.0.1:5001/health" -ForegroundColor White
Write-Host "  - Invocations:   POST http://127.0.0.1:5001/invocations" -ForegroundColor White
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""
Write-Host "="*80 -ForegroundColor Cyan

# 设置环境变量
$env:DEEPSEEK_API_KEY = "sk-d78a18225b78463f8868e299a8c0744d"

# 启动 MLflow 服务
mlflow models serve -m "runs:/495fe3bdf65c4144826cb6da3592648a/ecu_agent_model" -p 5001 --env-manager local --no-conda
