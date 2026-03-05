# 停止占用 5001 端口的进程
# 使用方法: .\stop-port-5001.ps1

$port = 5001
$ErrorActionPreference = "Stop"

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "停止占用端口 $port 的进程" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "查找占用端口 $port 的进程..." -ForegroundColor Yellow

# 查找占用端口的进程
$processes = netstat -ano | Select-String ":$port" | ForEach-Object {
    $parts = $_.ToString().Trim() -split '\s+'
    $pid = $parts[-1]
    $state = $parts[3]  # LISTENING, ESTABLISHED, etc.

    if ($pid -match '^\d+$') {
        @{
            PID = $pid
            State = $state
            Line = $_.ToString()
        }
    }
} | Where-Object { $_ -ne $null }

if ($processes) {
    Write-Host ""
    Write-Host "找到以下进程:" -ForegroundColor Yellow

    foreach ($proc in $processes | Select-Object -Unique) {
        Write-Host "  PID: $($proc.PAD), State: $($proc.State)" -ForegroundColor White

        try {
            # 获取进程名称
            $processInfo = Get-Process -Id $proc.PID -ErrorAction SilentlyContinue
            if ($processInfo) {
                Write-Host "      名称: $($processInfo.ProcessName)" -ForegroundColor Gray
            }
        } catch {
            Write-Host "      (无法获取进程信息)" -ForegroundColor Gray
        }
    }

    Write-Host ""
    Write-Host "正在停止进程..." -ForegroundColor Yellow

    $stopped = 0
    $failed = 0

    foreach ($proc in $processes | Select-Object -Unique -ExpandProperty PID) {
        try {
            taskkill /PID $proc /F 2>$null | Out-Null
            Write-Host "  ✓ 已停止进程 $proc" -ForegroundColor Green
            $stopped++
        } catch {
            Write-Host "  ✗ 停止进程 $proc 失败" -ForegroundColor Red
            $failed++
        }
    }

    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host "完成!" -ForegroundColor Green
    Write-Host "  停止: $stopped 个进程" -ForegroundColor Green
    if ($failed -gt 0) {
        Write-Host "  失败: $failed 个进程" -ForegroundColor Red
    }
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host ""

    # 验证
    Write-Host "验证端口 $port 状态..." -ForegroundColor Yellow
    Start-Sleep -Milliseconds 500

    $remaining = netstat -ano | Select-String ":$port"
    if ($remaining) {
        Write-Host "  ⚠ 端口仍被占用，可能需要稍等片刻" -ForegroundColor Yellow
        Write-Host "    或尝试手动停止相关进程" -ForegroundColor Cyan
    } else {
        Write-Host "  ✓ 端口 $port 已释放" -ForegroundColor Green
    }

} else {
    Write-Host ""
    Write-Host "未找到占用端口 $port 的进程" -ForegroundColor Green
    Write-Host "端口 $port 当前可用" -ForegroundColor Cyan
    Write-Host ""
}
