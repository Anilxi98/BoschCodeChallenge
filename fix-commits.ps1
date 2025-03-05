# Script to rewrite Git commit messages

# Fix commit 67dbb6e
$env:GIT_COMMITTER_DATE = git show -s --format=%ci 67dbb6e
$env:GIT_AUTHOR_DATE = git show -s --format=%ai 67dbb6e

git checkout 67dbb6e
git commit --amend -m "docs: Improve documentation structure and add quick start guide

- Reorganize documentation into Getting Started, Docker, and Reference sections
- Add comprehensive QUICK_START.md with 3-step setup guide
- Add POWERSHELL_GUIDE.md with detailed usage instructions
- Add LOCAL_API_GUIDE.md with complete API reference
- Update README.md quick start section
- Add start-simple-api.ps1 for easiest service startup
- Update ask.ps1 client script
- Improve documentation clarity and accessibility
- Fix absolute paths to relative paths
- Add example questions and troubleshooting guides

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>"

# Move back to main and continue with next commit
git checkout main

# Fix commit abdc738
$env:GIT_COMMITTER_DATE = git show -s --format=%ci abdc738
$env:GIT_AUTHOR_DATE = git show -s --format=%ai abdc738

git checkout abdc738
git commit --amend -m "docs: Add comprehensive documentation and project structure

- Add complete project documentation structure
- Include CLAUDE.md for AI assistant guidance
- Add detailed README with badges and architecture diagrams
- Organize documentation in docs/ folder
- Add deployment instructions and quick start guides
- Include evaluation results and success metrics
- Add PowerShell client tools and testing scripts
- Update project structure to be modular and maintainable

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>"

# Return to main and move forward
git checkout main
git cherry-pick 67dbb6e

Write-Host "Commit messages updated successfully!" -ForegroundColor Green
