<#
init_repo.ps1 — 在 GitHub_Repo_Ready 里初始化 git 仓库并做首次提交。

用法：
  powershell -ExecutionPolicy Bypass -File init_repo.ps1
  powershell -ExecutionPolicy Bypass -File init_repo.ps1 -RepoUrl https://github.com/<账号>/<仓库>

作用：
  1. 检查 git 与提交身份
  2. 检查单文件大小（GitHub 单文件上限 100MB，超过 50MB 提前告警）
  3. git init -b main / add / commit
  4. 若给了 -RepoUrl，则配置 origin；否则打印需要你执行的 remote add + push 命令

不访问网络、不 push。推送必须由你执行（需要你的 GitHub 凭据）。
#>
param(
    [string]$RepoUrl = "",
    [string]$Root = $PSScriptRoot
)

$ErrorActionPreference = "Stop"

function Fail($msg) { Write-Error $msg; exit 2 }

# 1. git 与身份
try { $null = git --version } catch { Fail "未找到 git，请先安装 Git for Windows" }
$name = (git config --global user.name) 2>$null
$email = (git config --global user.email) 2>$null
if (-not $name -or -not $email) {
    Write-Warning "git 提交身份未配置，请先执行："
    Write-Output '  git config --global user.name  "你的名字"'
    Write-Output '  git config --global user.email "你的邮箱"'
    exit 2
}
Write-Output ("git 身份已配置：{0}" -f $name)

# 2. 体积检查
$big = Get-ChildItem $Root -Recurse -File -Force |
    Where-Object { $_.FullName -notmatch '\\\.git\\' -and $_.Length -gt 50MB }
if ($big) {
    Write-Warning "以下文件超过 50MB（GitHub 单文件上限 100MB）："
    $big | ForEach-Object { Write-Output ("  {0}  {1} MB" -f $_.FullName, [math]::Round($_.Length/1MB,1)) }
}

# 3. 初始化与提交
Push-Location $Root
try {
    if (Test-Path (Join-Path $Root ".git")) {
        Write-Output "已存在 .git，跳过 init"
    } else {
        git init -b main | Out-Null
        Write-Output "git init -b main 完成"
    }
    git add -A
    $staged = (git diff --cached --name-only | Measure-Object).Count
    if ($staged -eq 0) {
        Write-Output "没有需要提交的改动"
    } else {
        git commit -m "Bohrium Playground: nine academic figure/PPT skills" | Out-Null
        Write-Output ("已提交 {0} 个文件" -f $staged)
    }

    if ($RepoUrl) {
        if ($RepoUrl -notmatch '^https://github\.com/[^/]+/[^/]+/?$') {
            Fail "RepoUrl 必须是 https://github.com/<账号>/<仓库>（不带 .git）"
        }
        $RepoUrl = $RepoUrl.TrimEnd('/')
        $existing = (git remote) 2>$null
        if ($existing -contains "origin") { git remote set-url origin "$RepoUrl.git" } else { git remote add origin "$RepoUrl.git" }
        Write-Output ("已配置 origin：{0}.git" -f $RepoUrl)
        Write-Output ""
        Write-Output "现在执行推送（需要你的 GitHub 凭据）："
        Write-Output "  git push -u origin main"
        Write-Output ""
        Write-Output "推送后回到 Final_Benchmark 生成九个 GITHUB_URL.txt："
        $cmd = '  powershell -ExecutionPolicy Bypass -File "' + (Join-Path $Root '..\Bohrium_Final_Submission\Final_Benchmark\make_github_urls.ps1') + '" -RepoUrl ' + $RepoUrl
        Write-Output $cmd
    } else {
        Write-Output ""
        Write-Output "下一步：在 GitHub 新建 Public 仓库，然后执行"
        Write-Output '  git remote add origin https://github.com/<账号>/<仓库>.git'
        Write-Output '  git push -u origin main'
        Write-Output "（或重新运行本脚本并加 -RepoUrl 参数自动配置 origin）"
    }
} finally {
    Pop-Location
}
