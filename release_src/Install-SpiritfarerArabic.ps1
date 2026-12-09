<#
.SYNOPSIS
  Installs the Spiritfarer Arabic localization mod (العربية) into Spiritfarer: Farewell Edition (Steam).
.DESCRIPTION
  Copies the mod files from .\files into the game folder. Never overwrites an existing game file:
  if a file already exists and differs, it is backed up to <game>\SpiritfarerArabic_backup\ first.
  Writes <game>\SpiritfarerArabic_install.log listing every file added, used by the uninstaller.
.PARAMETER GamePath
  Optional. The Spiritfarer install folder (the one containing Spiritfarer.exe). Auto-detected from Steam if omitted.
#>
param([string]$GamePath)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$src = Join-Path $here 'files'

. (Join-Path $here 'SpiritfarerArabic-Common.ps1')

if (-not $GamePath) { $GamePath = Find-Game }
if (-not $GamePath -or -not (Test-Path (Join-Path $GamePath 'Spiritfarer.exe'))) {
    Write-Host 'Could not find Spiritfarer automatically.' -ForegroundColor Yellow
    $GamePath = (Read-Host 'Paste the folder that contains Spiritfarer.exe (e.g. D:\SteamLibrary\steamapps\common\Kami)').Trim('"', ' ')
}
if (-not $GamePath -or -not (Test-Path (Join-Path $GamePath 'Spiritfarer.exe'))) {
    Write-Host 'Spiritfarer was not found automatically.' -ForegroundColor Yellow
    Write-Host 'Run again with:  .\Install-SpiritfarerArabic.ps1 -GamePath "D:\path\to\Spiritfarer"'
    exit 1
}
if (Test-GameRunning $GamePath) { Write-Host 'Please close Spiritfarer first.' -ForegroundColor Yellow; exit 1 }
if (-not (Test-Path $src)) { Write-Host "Mod files not found at $src" -ForegroundColor Red; exit 1 }

Write-Host "Installing Spiritfarer Arabic into: $GamePath"
$backup = Join-Path $GamePath 'SpiritfarerArabic_backup'
$log = Join-Path $GamePath 'SpiritfarerArabic_install.log'
$prev = @(); if (Test-Path $log) { $prev = Get-Content $log -Encoding UTF8 | Where-Object { $_ -and -not $_.StartsWith('#') } }
$added = New-Object System.Collections.Generic.List[string]
$backedUp = 0
foreach ($f in Get-ChildItem $src -Recurse -File -Force) {
    $rel = $f.FullName.Substring($src.Length + 1)
    $dst = Join-Path $GamePath $rel
    $preexisting = $false
    if (Test-Path $dst) {
        $same = (Get-FileHash $dst).Hash -eq (Get-FileHash $f.FullName).Hash
        # an identical file already there (e.g. an existing BepInEx install, or a reinstall) is not recorded as ours,
        # unless a previous install of this mod recorded it
        if ($same -and -not ($prev -contains $rel)) { $preexisting = $true }
        # back up only genuine pre-existing files, never files a previous install of this mod put there
        if (-not $same -and -not ($prev -contains $rel)) {
            $b = Join-Path $backup $rel
            New-Item -ItemType Directory -Force (Split-Path $b) | Out-Null
            if (-not (Test-Path $b)) { Copy-Item $dst $b; $backedUp++ }
        }
    }
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    Copy-Item $f.FullName $dst -Force
    if (-not $preexisting) { $added.Add($rel) }
}
foreach ($r in $prev) { if (-not $added.Contains($r)) { $added.Add($r) } }  # keep files from earlier installs so uninstall still removes them
$header = "# Spiritfarer Arabic install log $(Get-Date -Format s)`n# game: $GamePath`n# files added (relative to the game folder):"
Set-Content -Path $log -Value ($header + "`n" + ($added -join "`n")) -Encoding UTF8
Write-Host "Done: $($added.Count) files installed, $backedUp pre-existing files backed up to $backup." -ForegroundColor Green
Write-Host 'Start the game, open Options > Language and choose العربية.'
