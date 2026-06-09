<#
.SYNOPSIS
  Install SkynetLabs Claude Code skills into ~/.claude/skills/

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts/install.ps1
  powershell -ExecutionPolicy Bypass -File scripts/install.ps1 caveman qa
#>
param([string[]]$Only)

$ErrorActionPreference = 'Stop'
$RepoDir    = Split-Path -Parent $PSScriptRoot
$SkillsSrc  = Join-Path $RepoDir 'skills'
$Dest       = if ($env:CLAUDE_SKILLS_DIR) { $env:CLAUDE_SKILLS_DIR } else { Join-Path $HOME '.claude\skills' }

New-Item -ItemType Directory -Force -Path $Dest | Out-Null

# leaf skill dirs: skills\<category>\<skill>
$all = Get-ChildItem -Path $SkillsSrc -Directory | ForEach-Object {
    Get-ChildItem -Path $_.FullName -Directory
}

$installed = 0; $skipped = 0
foreach ($src in $all) {
    if ($Only -and ($Only -notcontains $src.Name)) { continue }
    $target = Join-Path $Dest $src.Name
    if (Test-Path $target) {
        Write-Host "  skip (exists): $($src.Name)"
        $skipped++
        continue
    }
    # try symlink (needs Dev Mode / admin); fall back to copy
    try {
        New-Item -ItemType SymbolicLink -Path $target -Target $src.FullName -ErrorAction Stop | Out-Null
    } catch {
        Copy-Item -Recurse -Path $src.FullName -Destination $target
    }
    Write-Host "  + $($src.Name)"
    $installed++
}

Write-Host ""
Write-Host "Done. Installed $installed, skipped $skipped -> $Dest"
Write-Host "Open Claude Code; skills are detected live. Invoke with /<skill-name> or let Claude auto-load them."
