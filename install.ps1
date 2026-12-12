<#
.SYNOPSIS
  Antigravity 公開技能裝備書 — Windows 自選安裝腳本（零個人資料版）
.DESCRIPTION
  僅從公開儲存庫下載您勾選的技能至本機全域技能資料夾（預設 %USERPROFILE%\.gemini\skills）。
  本腳本不含任何個人帳號、密碼、API Key 或私有設定檔。
.EXAMPLE
  # 互動模式（顯示說明與選單，自由選擇要安裝的組合包或技能）
  irm https://raw.githubusercontent.com/diberchi/antigravity-skillbook/main/install.ps1 | iex

  # 指定安裝特定技能（通常由網頁勾選自動產生）
  & ([scriptblock]::Create((irm https://raw.githubusercontent.com/diberchi/antigravity-skillbook/main/install.ps1))) -Skills "es-math-exam,docx,pdf"
#>
param(
    [string]$Skills = "",
    [string]$Target = "gemini" # gemini (~/.gemini/skills) | claude (~/.claude/skills) | both
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$RepoUrl = "https://github.com/diberchi/antigravity-skillbook.git"

$Bundles = @{
    "1" = @{
        Name = "教師教學與出題包 (14 項)"
        Items = @("es-math-exam","es-math-context-questions","es-math-geometry","exam-assessment-expert","special-ed-udl-assistant","teaching-minigames","edu_3d_game_workflow","fangfang-nature","fangfang-prompt-card","taiwanese-rt-language","school-comic-assistant","school-counseling-parent-comm","school-media-visual-designer","taiwan-school-admin-docs")
    }
    "2" = @{
        Name = "文件、簡報與寫作效率包 (11 項)"
        Items = @("docx","xlsx","pptx","pdf","genoffice","ppt-master","revealjs","infographic-builder","speak-human-tw","deep-research","deep-research-explainer")
    }
    "3" = @{
        Name = "影音、動畫與配音創作包 (14 項)"
        Items = @("claude-video-specs","ai-voiceover-video","video-autopilot","video-director","talking-head-fx","moneyprinterturbo-video","srt-whiteboard-animation","taiwanese-nostalgia-video","shanshiba-drama","rap-battle","blender-previs","youtube-thumbnail-beautifier","yt-dlp","watch")
    }
    "4" = @{
        Name = "網頁設計與開發工具包 (10 項)"
        Items = @("impeccable","ui-ux-pro-max","agent-browser","web-clone","threejs","gsap-core","gsap-scrolltrigger","landing-page-design","diagnosing-bugs","netlify-deploy")
    }
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   Antigravity 公開技能裝備書 — 自選安裝精靈 (Windows)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " [安裝前說明]" -ForegroundColor Yellow
Write-Host "  1. 本套件僅包含公開工具技能（純 SKILL.md 與公開腳本）。"
Write-Host "  2. 完全不含任何個人資料、帳號密碼、API Key 或私有設定。"
Write-Host "  3. 技能將安裝至您的個人資料夾，不會影響您既有的系統設定。"
Write-Host ""

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "[錯誤] 找不到 Git，請先安裝 Git for Windows (https://git-scm.com/) 後再執行。" -ForegroundColor Red
    exit 1
}

$SelectedList = @()
$InstallAll = $false

if ([string]::IsNullOrWhiteSpace($Skills)) {
    Write-Host "請選擇您要安裝的技能組合（輸入編號）：" -ForegroundColor Green
    Write-Host "  [1] $($Bundles['1'].Name)"
    Write-Host "  [2] $($Bundles['2'].Name)"
    Write-Host "  [3] $($Bundles['3'].Name)"
    Write-Host "  [4] $($Bundles['4'].Name)"
    Write-Host "  [5] 全部公開技能（130 項完整安裝）"
    Write-Host "  [6] 自行輸入技能名稱（以逗號分隔，例如：docx,pdf,es-math-exam）"
    Write-Host "  [0] 取消安裝"
    Write-Host ""
    $choice = Read-Host "請輸入選項 [0-6]（可多選組合如 1,2）"

    if ($choice -eq "0" -or [string]::IsNullOrWhiteSpace($choice)) {
        Write-Host "已取消安裝。" -ForegroundColor Yellow
        exit 0
    } elseif ($choice -eq "5") {
        $InstallAll = $true
    } elseif ($choice -eq "6") {
        $custom = Read-Host "請輸入技能名稱（逗號分隔）"
        $SelectedList = $custom.Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" }
    } else {
        $picks = $choice.Split(",") | ForEach-Object { $_.Trim() }
        foreach ($p in $picks) {
            if ($Bundles.ContainsKey($p)) {
                $SelectedList += $Bundles[$p].Items
            }
        }
        $SelectedList = $SelectedList | Select-Object -Unique
    }
} elseif ($Skills.ToUpper() -eq "ALL") {
    $InstallAll = $true
} else {
    $SelectedList = $Skills.Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" } | Select-Object -Unique
}

if (-not $InstallAll -and $SelectedList.Count -eq 0) {
    Write-Host "[提示] 未選擇任何有效技能，已結束。" -ForegroundColor Yellow
    exit 0
}

$TmpDir = Join-Path $env:TEMP ("agy_skillbook_" + [guid]::NewGuid().ToString("N").Substring(0,8))
try {
    if ($InstallAll) {
        Write-Host "[1/2] 正在下載全部公開技能..." -ForegroundColor Cyan
        git clone --depth 1 --filter=blob:none --sparse $RepoUrl $TmpDir | Out-Null
        git -C $TmpDir sparse-checkout set skills | Out-Null
    } else {
        Write-Host "[1/2] 正在精準下載所選的 $($SelectedList.Count) 項技能..." -ForegroundColor Cyan
        git clone --depth 1 --filter=blob:none --sparse $RepoUrl $TmpDir | Out-Null
        $sparsePaths = $SelectedList | ForEach-Object { "skills/$_" }
        git -C $TmpDir sparse-checkout set @sparsePaths | Out-Null
    }

    $SrcSkills = Join-Path $TmpDir "skills"
    if (-not (Test-Path $SrcSkills)) {
        throw "找不到對應的技能資料夾，請確認技能名稱是否正確。"
    }

    $TargetDirs = @()
    if ($Target -eq "claude") {
        $TargetDirs += (Join-Path $HOME ".claude\skills")
    } elseif ($Target -eq "both") {
        $TargetDirs += (Join-Path $HOME ".gemini\skills")
        $TargetDirs += (Join-Path $HOME ".claude\skills")
    } else {
        $TargetDirs += (Join-Path $HOME ".gemini\skills")
    }

    Write-Host "[2/2] 正在安裝至本機全域技能目錄..." -ForegroundColor Cyan
    $InstalledCount = 0
    $SkillFolders = Get-ChildItem -Path $SrcSkills -Directory
    foreach ($dir in $TargetDirs) {
        if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
        foreach ($sf in $SkillFolders) {
            $dest = Join-Path $dir $sf.Name
            if (Test-Path $dest) { Remove-Item -Path $dest -Recurse -Force }
            Copy-Item -Path $sf.FullName -Destination $dest -Recurse -Force
        }
    }
    $InstalledCount = $SkillFolders.Count

    Write-Host ""
    Write-Host "[成功] 已安裝 $InstalledCount 項技能至：$($TargetDirs -join ', ')" -ForegroundColor Green
    Write-Host "請重新啟動或重新載入您的 Antigravity / AI 工具即可開始使用！" -ForegroundColor Green
} finally {
    if (Test-Path $TmpDir) { Remove-Item -Path $TmpDir -Recurse -Force -ErrorAction SilentlyContinue }
}
