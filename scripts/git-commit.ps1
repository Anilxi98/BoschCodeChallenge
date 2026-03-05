# Git 提交脚本
# 使用方法: .\git-commit.ps1

$ErrorActionPreference = "Stop"

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "Git 提交脚本 - Bosch ME Engineering Assistant" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Git 状态
Write-Host "步骤 1: 检查 Git 状态..." -ForegroundColor Yellow
$gitStatus = git status --short

if ($gitStatus) {
    Write-Host "未暂存的更改:" -ForegroundColor White
    Write-Host $gitStatus
    Write-Host ""
} else {
    Write-Host "工作目录是干净的" -ForegroundColor Green
    Write-Host ""
}

# 添加所有文件
Write-Host "步骤 2: 添加文件到 Git..." -ForegroundColor Yellow
git add .

Write-Host "  ✓ 文件已添加" -ForegroundColor Green
Write-Host ""

# 显示将要提交的文件
Write-Host "步骤 3: 查看提交内容..." -ForegroundColor Yellow
$gitStatus = git status --short

Write-Host "  将要提交的文件:" -ForegroundColor Cyan
Write-Host $gitStatus
Write-Host ""

# 统计文件
$modified = (git diff --cached --name-only | Measure-Object).Count
$added = (git diff --cached --diff-filter=A --name-only | Measure-Object).Count
$deleted = (git diff --cached --diff-filter=D --name-only | Measure-Object).Count

Write-Host "  文件统计:" -ForegroundColor Cyan
Write-Host "    修改: $modified" -ForegroundColor White
Write-Host "    新增: $added" -ForegroundColor White
Write-Host "    删除: $deleted" -ForegroundColor White
Write-Host ""

# 提交信息
$commitMessage = @"
Complete Bosch ME Engineering Assistant project

✅ Features:
- MLflow REST API service (not Flask)
- LangGraph agent with intelligent routing
- Multi-source RAG (ECU-700 and ECU-800 series)
- Code-based model saving (avoids serialization issues)
- PowerShell client tools for interaction
- Docker containerization support

✅ Evaluation Results:
- Accuracy: 90% (9/10 questions correct)
- Average Response Time: ~6 seconds
- SLA Compliance: 100% (<20s)

✅ Documentation:
- README.md (quick start guide)
- docs/ folder with 28 detailed documents
- PROJECT_PRESENTATION.md (complete documentation)
- COMMANDS_REFERENCE.md (command quick reference)

✅ Tech Stack:
- Python 3.10+
- LangChain & LangGraph
- MLflow 2.10+
- FAISS vector store
- Sentence Transformers
- DeepSeek API

✅ Model URI: runs:/495fe3bdf65c4144826cb6da3592648a/ecu_agent_model
"@

Write-Host "步骤 4: 提交更改..." -ForegroundColor Yellow
Write-Host ""
Write-Host "提交信息:" -ForegroundColor Cyan
Write-Host $commitMessage
Write-Host ""

# 执行提交
try {
    git commit -m $commitMessage
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Green
    Write-Host "✓ 提交成功！" -ForegroundColor Green
    Write-Host "================================================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "下一步:" -ForegroundColor Yellow
    Write-Host "  1. 查看提交: git log --oneline -1" -ForegroundColor White
    Write-Host "  2. 推送到远程: git push" -ForegroundColor White
    Write-Host ""
} catch {
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Red
    Write-Host "✗ 提交失败" -ForegroundColor Red
    Write-Host "================================================================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "错误: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    exit 1
}
