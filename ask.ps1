# Windows PowerShell 客户端脚本 - 直接问问题
# 使用方法：
#   .\ask.ps1 "What is the max temperature of ECU-750?"

param(
    [Parameter(Mandatory=$false)]
    [string]$Question = ""
)

# API 地址
$apiUrl = "http://127.0.0.1:5001/invocations"

# 如果没有提供问题，进入交互模式
if ([string]::IsNullOrWhiteSpace($Question)) {
    Write-Host "="*80 -ForegroundColor Cyan
    Write-Host "ECU Engineering Assistant - 交互式问答" -ForegroundColor Cyan
    Write-Host "="*80 -ForegroundColor Cyan
    Write-Host ""
    Write-Host "输入 'exit' 或 'quit' 退出" -ForegroundColor Yellow
    Write-Host "输入 'help' 查看帮助" -ForegroundColor Yellow
    Write-Host ""

    while ($true) {
        Write-Host "请输入问题: " -ForegroundColor Green -NoNewline
        $Question = Read-Host

        if ([string]::IsNullOrWhiteSpace($Question)) {
            continue
        }

        if ($Question -eq "exit" -or $Question -eq "quit") {
            Write-Host "再见！" -ForegroundColor Cyan
            break
        }

        if ($Question -eq "help") {
            Write-Host ""
            Write-Host "可用命令:" -ForegroundColor Yellow
            Write-Host "  exit/quit - 退出程序" -ForegroundColor White
            Write-Host "  help     - 显示帮助" -ForegroundColor White
            Write-Host ""
            Write-Host "示例问题:" -ForegroundColor Yellow
            Write-Host "  What is the max temperature of ECU-750?" -ForegroundColor White
            Write-Host "  How much RAM does ECU-850 have?" -ForegroundColor White
            Write-Host "  Compare ECU-850 and ECU-850b" -ForegroundColor White
            Write-Host ""
            continue
        }

        # 发送问题
        try {
            Write-Host ""
            Write-Host "思考中..." -ForegroundColor Yellow

            $body = @{
                question = $Question
            } | ConvertTo-Json

            $response = Invoke-RestMethod -Uri $apiUrl -Method Post -Body $body -ContentType "application/json" -TimeoutSec 60

            Write-Host ""
            Write-Host "问题: " -ForegroundColor Green -NoNewline
            Write-Host $response.question -ForegroundColor White
            Write-Host ""
            Write-Host "答案: " -ForegroundColor Green
            Write-Host $response.answer -ForegroundColor White
            Write-Host ""
            Write-Host "-"*80 -ForegroundColor Gray

        } catch {
            Write-Host ""
            Write-Host "错误: $_" -ForegroundColor Red
            Write-Host ""
            Write-Host "请确保 API 服务正在运行！" -ForegroundColor Yellow
            Write-Host "启动命令: .\start-api.ps1" -ForegroundColor Yellow
            Write-Host ""
        }
    }
} else {
    # 单次问答模式
    Write-Host "问题: $Question" -ForegroundColor Green

    try {
        Write-Host "思考中..." -ForegroundColor Yellow

        $body = @{
            question = $Question
        } | ConvertTo-Json

        $response = Invoke-RestMethod -Uri $apiUrl -Method Post -Body $body -ContentType "application/json" -TimeoutSec 60

        Write-Host ""
        Write-Host "答案: " -ForegroundColor Green
        Write-Host $response.answer -ForegroundColor White
        Write-Host ""

    } catch {
        Write-Host ""
        Write-Host "错误: $_" -ForegroundColor Red
        Write-Host ""
        Write-Host "请确保 API 服务正在运行！" -ForegroundColor Yellow
        Write-Host "启动命令: .\start-api.ps1" -ForegroundColor Yellow
        Write-Host ""
    }
}
