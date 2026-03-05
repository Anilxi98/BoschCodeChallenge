# 快速测试 API 服务

Write-Host "="*80 -ForegroundColor Cyan
Write-Host "ECU Engineering Assistant - 快速测试" -ForegroundColor Cyan
Write-Host "="*80 -ForegroundColor Cyan
Write-Host ""

$apiUrl = "http://127.0.0.1:5001"

# 测试 1: 健康检查
Write-Host "测试 1: 健康检查..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$apiUrl/health" -Method Get -TimeoutSec 5
    Write-Host "✓ 服务状态: $($response.status)" -ForegroundColor Green
    Write-Host "  版本: $($response.version)" -ForegroundColor Gray
} catch {
    Write-Host "✗ 服务未运行" -ForegroundColor Red
    Write-Host ""
    Write-Host "请先启动服务：" -ForegroundColor Yellow
    Write-Host "  .\start-api.ps1" -ForegroundColor Cyan
    exit 1
}

Write-Host ""

# 测试 2: 简单问题
Write-Host "测试 2: 简单问题..." -ForegroundColor Yellow
try {
    $body = @{
        question = "What is the maximum temperature of ECU-750?"
    } | ConvertTo-Json

    $response = Invoke-RestMethod -Uri "$apiUrl/invocations" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 60

    Write-Host "✓ 问题: $($response.question)" -ForegroundColor Green
    Write-Host "  答案: $($response.answer)" -ForegroundColor Gray
} catch {
    Write-Host "✗ 请求失败: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "="*80 -ForegroundColor Cyan
Write-Host "测试完成！" -ForegroundColor Green
Write-Host "="*80 -ForegroundColor Cyan
Write-Host ""
Write-Host "使用方法：" -ForegroundColor Yellow
Write-Host "1. 启动服务: .\start-api.ps1" -ForegroundColor White
Write-Host "2. 交互式问答: .\ask.ps1" -ForegroundColor White
Write-Host "3. 单次提问: .\ask.ps1 'Your question here'" -ForegroundColor White
Write-Host ""
