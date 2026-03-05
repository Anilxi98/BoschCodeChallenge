# Docker ECU Agent - 一键启动脚本
# 使用方法: .\start-docker-ecua.ps1

param(
    [string]$ApiKey = "sk-d78a18225b78463f8868e299a8c0744d",
    [switch]$Rebuild,
    [switch]$Clean
)

$ErrorActionPreference = "Stop"

function Write-Header {
    param([string]$Title)
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host $Title -ForegroundColor Cyan
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host ""
}

function Stop-Port5001 {
    Write-Host "检查端口 5001..." -ForegroundColor Yellow

    $port = 5001
    $processes = netstat -ano | Select-String ":$port" | ForEach-Object {
        $parts = $_.ToString().Trim() -split '\s+'
        $parts[-1]
    } | Select-Object -Unique | Where-Object { $_ -match '^\d+$' }

    if ($processes) {
        foreach ($pid in $processes) {
            Write-Host "  停止进程 $pid..." -ForegroundColor Yellow
            taskkill /PID $pid /F | Out-Null
        }
        Write-Host "  ✓ 端口 5001 已释放" -ForegroundColor Green
    } else {
        Write-Host "  ✓ 端口 5001 未被占用" -ForegroundColor Green
    }
}

function Stop-DockerContainer {
    Write-Host "检查 Docker 容器..." -ForegroundColor Yellow

    $containerExists = docker ps -a --format '{{.Names}}' | Select-String "ecu-agent"

    if ($containerExists) {
        Write-Host "  停止旧容器..." -ForegroundColor Yellow
        docker stop ecu-agent 2>$null | Out-Null
        docker rm ecu-agent 2>$null | Out-Null
        Write-Host "  ✓ 旧容器已删除" -ForegroundColor Green
    } else {
        Write-Host "  ✓ 无旧容器" -ForegroundColor Green
    }
}

function Build-DockerImage {
    Write-Host "构建 Docker 镜像..." -ForegroundColor Yellow
    Write-Host "  这可能需要几分钟时间..." -ForegroundColor Cyan

    $buildCmd = "docker build -f Dockerfile.mlflow -t ecu-agent:latest ."

    try {
        Invoke-Expression $buildCmd | Out-Host
        Write-Host "  ✓ 镜像构建成功" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "  ✗ 镜像构建失败" -ForegroundColor Red
        Write-Host "  错误: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Start-DockerContainer {
    Write-Host "启动 Docker 容器..." -ForegroundColor Yellow

    $envVar = "DEEPSEEK_API_KEY=$ApiKey"

    $runCmd = @"
docker run -d `
    --name ecu-agent `
    --restart unless-stopped `
    -p 5001:5001 `
    -e $envVar `
    ecu-agent:latest
"@

    try {
        Invoke-Expression $runCmd | Out-Null
        Write-Host "  ✓ 容器已启动" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "  ✗ 容器启动失败" -ForegroundColor Red
        Write-Host "  错误: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Test-DockerHealth {
    Write-Host "等待容器启动..." -ForegroundColor Yellow
    Start-Sleep -Seconds 15

    Write-Host "健康检查..." -ForegroundColor Yellow

    $maxRetries = 4
    $retryCount = 0

    while ($retryCount -lt $maxRetries) {
        try {
            $response = Invoke-RestMethod -Uri "http://localhost:5001/health" -Method Get -TimeoutSec 10
            Write-Host "  ✓ 容器健康: $($response.status)" -ForegroundColor Green
            return $true
        } catch {
            $retryCount++
            if ($retryCount -lt $maxRetries) {
                Write-Host "  重试 $retryCount/$maxRetries..." -ForegroundColor Yellow
                Start-Sleep -Seconds 10
            }
        }
    }

    Write-Host "  ⚠ 健康检查超时，但容器可能仍在启动" -ForegroundColor Yellow
    Write-Host "  使用 'docker logs -f ecu-agent' 查看日志" -ForegroundColor Cyan
    return $false
}

function Show-Commands {
    Write-Host ""
    Write-Host "常用命令:" -ForegroundColor Yellow
    Write-Host "  查看日志: docker logs -f ecu-agent" -ForegroundColor White
    Write-Host "  停止容器: docker stop ecu-agent" -ForegroundColor White
    Write-Host "  重启容器: docker restart ecu-agent" -ForegroundColor White
    Write-Host "  删除容器: docker rm -f ecu-agent" -ForegroundColor White
    Write-Host ""
    Write-Host "测试命令:" -ForegroundColor Yellow
    Write-Host "  健康检查: Invoke-RestMethod -Uri 'http://localhost:5001/health' -Method Get" -ForegroundColor White
    Write-Host "  提问: .\ask-docker.ps1 'Your question'" -ForegroundColor White
    Write-Host ""
}

# ==================== 主程序 ====================

Write-Header "ECU Agent - Docker 部署"

# 清理模式
if ($Clean) {
    Write-Host "清理模式: 删除容器和镜像" -ForegroundColor Yellow
    Stop-DockerContainer
    docker rmi ecu-agent:latest 2>$null | Out-Null
    Write-Host "  ✓ 清理完成" -ForegroundColor Green
    exit
}

# 步骤 1: 清理端口和容器
Write-Host "步骤 1: 环境清理" -ForegroundColor Cyan
Stop-Port5001
Stop-DockerContainer

# 步骤 2: 构建镜像（如果需要）
if ($Rebuild) {
    Write-Host ""
    Write-Host "步骤 2: 构建镜像" -ForegroundColor Cyan
    $buildSuccess = Build-DockerImage
    if (-not $buildSuccess) {
        Write-Host ""
        Write-Host "构建失败，部署中止" -ForegroundColor Red
        exit 1
    }
}

# 步骤 3: 启动容器
Write-Host ""
Write-Host "步骤 3: 启动容器" -ForegroundColor Cyan
$startSuccess = Start-DockerContainer

if (-not $startSuccess) {
    Write-Host ""
    Write-Host "启动失败，部署中止" -ForegroundColor Red
    exit 1
}

# 步骤 4: 健康检查
Write-Host ""
Write-Host "步骤 4: 健康检查" -ForegroundColor Cyan
Test-DockerHealth

# 完成
Write-Header "部署完成"

Write-Host "容器信息:" -ForegroundColor Cyan
Write-Host "  名称: ecu-agent" -ForegroundColor White
Write-Host "  端口: 5001" -ForegroundColor White
Write-Host "  API: http://localhost:5001/invocations" -ForegroundColor White
Write-Host "  健康: http://localhost:5001/health" -ForegroundColor White

Write-Host ""
Write-Host "下一步:" -ForegroundColor Yellow
Write-Host "  1. 查看日志: docker logs -f ecu-agent" -ForegroundColor White
Write-Host "  2. 测试服务: .\test-docker-ecua.ps1" -ForegroundColor White
Write-Host "  3. 开始提问: .\ask-docker.ps1 'Your question'" -ForegroundColor White
Write-Host ""

Show-Commands
