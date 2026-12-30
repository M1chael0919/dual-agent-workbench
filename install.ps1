<#
.SYNOPSIS
  Install dual-agent-workbench into Antigravity, Codex CLI, Claude Code, Cursor, or Gemini CLI.
.EXAMPLE
  .\install.ps1 -Target antigravity
  .\install.ps1 -Target all
  .\install.ps1 -Target cursor -ProjectDir C:\path\to\repo
#>
param(
  [ValidateSet("antigravity", "codex", "claude", "cursor", "gemini", "all")]
  [string]$Target = "antigravity",
  [string]$ProjectDir = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillSrc = Join-Path $RepoRoot "skills\dual-agent-workbench"

function Copy-CleanDir([string]$Src, [string]$Dst) {
  New-Item -ItemType Directory -Force -Path $Dst | Out-Null
  Copy-Item -Path (Join-Path $Src "*") -Destination $Dst -Recurse -Force
}

function Install-Antigravity {
  $dst = Join-Path $env:USERPROFILE ".gemini\config\plugins\dual-agent-workbench"
  New-Item -ItemType Directory -Force -Path (Join-Path $dst "rules"), (Join-Path $dst "skills\dual-agent-workbench") | Out-Null
  Copy-Item (Join-Path $RepoRoot "plugin.json") (Join-Path $dst "plugin.json") -Force
  Copy-Item (Join-Path $RepoRoot "README.md") (Join-Path $dst "README.md") -Force
  Copy-Item (Join-Path $RepoRoot "rules\AGENTS.md") (Join-Path $dst "rules\AGENTS.md") -Force
  Copy-CleanDir $SkillSrc (Join-Path $dst "skills\dual-agent-workbench")
  Write-Host "[OK] Antigravity plugin installed -> $dst"
}

function Install-Codex {
  $base = if ($ProjectDir) { Join-Path $ProjectDir ".agents\skills\dual-agent-workbench" } else { Join-Path $env:USERPROFILE ".codex\skills\dual-agent-workbench" }
  Copy-CleanDir $SkillSrc $base
  Write-Host "[OK] Codex CLI skill installed -> $base"
}

function Install-Claude {
  $base = if ($ProjectDir) { Join-Path $ProjectDir ".claude\skills\dual-agent-workbench" } else { Join-Path $env:USERPROFILE ".claude\skills\dual-agent-workbench" }
  Copy-CleanDir $SkillSrc $base
  Write-Host "[OK] Claude Code skill installed -> $base"
}

function Install-Cursor {
  $root = if ($ProjectDir) { $ProjectDir } else { $env:USERPROFILE }
  $ruleDst = Join-Path $root ".cursor\rules"
  $skillDst = Join-Path $root ".cursor\skills\dual-agent-workbench"
  New-Item -ItemType Directory -Force -Path $ruleDst | Out-Null
  Copy-Item (Join-Path $RepoRoot ".cursor\rules\dual-agent-workbench.mdc") (Join-Path $ruleDst "dual-agent-workbench.mdc") -Force
  Copy-CleanDir $SkillSrc $skillDst
  Write-Host "[OK] Cursor rule + skill installed -> $root\.cursor"
}

function Install-GeminiCli {
  $base = if ($ProjectDir) { Join-Path $ProjectDir ".gemini\skills\dual-agent-workbench" } else { Join-Path $env:USERPROFILE ".gemini\skills\dual-agent-workbench" }
  Copy-CleanDir $SkillSrc $base
  Write-Host "[OK] Gemini CLI skill installed -> $base"
}

$targets = if ($Target -eq "all") { @("antigravity", "codex", "claude", "cursor", "gemini") } else { @($Target) }
foreach ($t in $targets) {
  switch ($t) {
    "antigravity" { Install-Antigravity }
    "codex"       { Install-Codex }
    "claude"      { Install-Claude }
    "cursor"      { Install-Cursor }
    "gemini"      { Install-GeminiCli }
  }
}
