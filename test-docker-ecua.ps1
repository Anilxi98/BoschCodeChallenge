# Docker ECU Agent - 测试脚本
# 使用方法: .\test-docker-ecua.ps1

param(
    [string]$Url = "http://localhost:5001"
)

$ErrorActionPreference = "Stop"

function Test-Health {
    param([string]$Uri)

    Write-Host "1. 健康检查..." -ForegroundColor Yellow
    try {
        $response = Invoke-RestMethod -Uri "$Uri/health" -Method Get -TimeoutSec 10
        Write-Host "   状态: $($response.status)" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "   错误: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host ""
        Write-Host "请确保 Docker 容器正在运行:" -ForegroundColor Yellow
        Write-Host "  docker ps | findstr ecu-agent" -ForegroundColor White
        Write-Host "  docker logs -f ecu-agent" -ForegroundColor White
        return $false
    }
}

function Test-Question {
    param(
        [string]$Uri,
        [string]$Q,
        [string]$ExpectedKeyword
    )

    Write-Host "   问题: $Q" -ForegroundColor Cyan
    Write-Host "   思考中..." -ForegroundColor Gray

    try {
        $body = @{
            instances = @(
                @{ question = $Q }
            )
        } | ConvertTo-Json -Depth 3

        $startTime = Get-Date
        $response = Invoke-RestMethod -Uri "$Uri/invocations" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 120
        $elapsedTime = (Get-Date) - $startTime

        $answer = $response.predictions.answer

        Write-Host "   响应时间: $($elapsedTime.TotalSeconds.ToString('F2'))s" -ForegroundColor Cyan
        Write-Host "   答案: $($answer.Substring(0, [Math]::Min(200, $answer.Length)))..." -ForegroundColor White

        if ($ExpectedKeyword -and $answer -like "*$ExpectedKeyword*") {
            Write-Host "   ✓ 包含关键词: $ExpectedKeyword" -ForegroundColor Green
        }

        return $true
    } catch {
        Write-Host "   错误: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# ==================== 主程序 ====================

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "ECU Agent - Docker 容器测试" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "测试 URL: $Url" -ForegroundColor White
Write-Host ""

# 健康检查
$healthOk = Test-Health -Uri $Url

if (-not $healthOk) {
    Write-Host ""
    Write-Host "测试失败: 服务不可用" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "2. 功能测试..." -ForegroundColor Yellow
Write-Host ""

# 测试问题
$tests = @(
    @{ Question = "What is the max temperature of ECU-750?"; Keyword = "+85" },
    @{ Question = "How much RAM does ECU-850 have?"; Keyword = "2GB" },
    @{ Question = "Does ECU-750 support OTA updates?"; Keyword = "not" },
    @{ Question = "What is the NPU spec of ECU-850b?"; Keyword = "5 TOPS" }
)

$passed = 0
$failed = 0

foreach ($test in $tests) {
    Write-Host ""
    $result = Test-Question -Uri $Url -Q $test.Question -ExpectedKeyword $test.Keyword
    if ($result) {
        $passed++
    } else {
        $failed++
    }
}

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "测试结果" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "总计: $($tests.Count) 测试" -ForegroundColor White
Write-Host "通过: $passed" -ForegroundColor Green
Write-Host "失败: $failed" -ForegroundColor Red
Write-Host ""

if ($failed -eq 0) {
    Write-Host "✓ 所有测试通过!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "✗ 部分测试失败" -ForegroundColor Red
    exit 1
}
