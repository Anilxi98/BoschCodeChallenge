# Docker ECU Agent - 问答脚本
# 使用方法: .\ask-docker.ps1 "Your question"

param(
    [Parameter(Position=0)]
    [string]$Question,

    [string]$Url = "http://localhost:5001"
)

function Ask-DockerAgent {
    param([string]$Q, [string]$Uri)

    if ([string]::IsNullOrWhiteSpace($Q)) {
        Write-Host "请提供问题" -ForegroundColor Red
        return
    }

    Write-Host "提问: $Q" -ForegroundColor Cyan
    Write-Host "思考中..." -ForegroundColor Yellow

    try {
        $body = @{
            instances = @(
                @{ question = $Q }
            )
        } | ConvertTo-Json -Depth 3

        $response = Invoke-RestMethod -Uri "$Uri/invocations" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 120

        Write-Host ""
        Write-Host $response.predictions.answer -ForegroundColor White
        Write-Host ""

        return $response.predictions.answer
    } catch {
        Write-Host ""
        Write-Host "错误: $($_.Exception.Message)" -ForegroundColor Red
        if ($_.ErrorDetails) {
            Write-Host "详情: $($_.ErrorDetails.Message)" -ForegroundColor Red
        }
        Write-Host ""

        if ($_.Exception.Message -match "连接") {
            Write-Host "提示: 请确保 Docker 容器正在运行" -ForegroundColor Yellow
            Write-Host "      使用 'docker ps' 检查容器状态" -ForegroundColor Yellow
        }

        return $null
    }
}

# 交互模式
if ([string]::IsNullOrWhiteSpace($Question)) {
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host "ECU Agent - Docker 容器问答 (交互模式)" -ForegroundColor Cyan
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "命令:" -ForegroundColor Yellow
    Write-Host "  输入问题并按回车" -ForegroundColor White
    Write-Host "  输入 'exit' 或 'quit' 退出" -ForegroundColor White
    Write-Host "  输入 'help' 查看示例" -ForegroundColor White
    Write-Host ""

    while ($true) {
        Write-Host "Question: " -NoNewline -ForegroundColor Green
        $input = Read-Host

        if ([string]::IsNullOrWhiteSpace($input)) {
            continue
        }

        if ($input -eq "exit" -or $input -eq "quit") {
            Write-Host "再见!" -ForegroundColor Cyan
            break
        }

        if ($input -eq "help") {
            Write-Host ""
            Write-Host "示例问题:" -ForegroundColor Yellow
            Write-Host "  - What is the max temperature of ECU-750?" -ForegroundColor White
            Write-Host "  - How much RAM does ECU-850 have?" -ForegroundColor White
            Write-Host "  - Compare ECU-850 and ECU-850b" -ForegroundColor White
            Write-Host "  - Does ECU-750 support OTA updates?" -ForegroundColor White
            Write-Host "  - How do I enable the NPU on ECU-850b?" -ForegroundColor White
            Write-Host ""
            continue
        }

        Ask-DockerAgent -Q $input -Uri $Url
    }
} else {
    # 单次提问模式
    Ask-DockerAgent -Q $Question -Uri $Url
}
