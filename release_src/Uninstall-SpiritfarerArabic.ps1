<#
.SYNOPSIS
  Removes the Spiritfarer Arabic mod and restores any game file the installer backed up.
.DESCRIPTION
  Deletes exactly the files listed in <game>\SpiritfarerArabic_install.log, the mod's config file, and - if BepInEx was
  installed by this mod - the files BepInEx generated while running (cache, config, log) unless -KeepBepInEx is given, removes folders left empty,
  and restores files from <game>\SpiritfarerArabic_backup\. Save games are never touched.
  If the game was left on Arabic, it falls back to its default language (English) on next launch.
#>
param([string]$GamePath, [switch]$KeepBepInEx)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $here 'SpiritfarerArabic-Common.ps1')

if (-not $GamePath) { $GamePath = Find-Game }
if (-not $GamePath -or -not (Test-Path (Join-Path $GamePath 'Spiritfarer.exe'))) {
    Write-Host 'Could not find Spiritfarer automatically.' -ForegroundColor Yellow
    $GamePath = (Read-Host 'Paste the folder that contains Spiritfarer.exe (e.g. D:\SteamLibrary\steamapps\common\Kami)').Trim('"', ' ')
}
if (-not $GamePath -or -not (Test-Path (Join-Path $GamePath 'Spiritfarer.exe'))) {
    Write-Host 'Spiritfarer was not found automatically. Run again with -GamePath "<folder containing Spiritfarer.exe>"' -ForegroundColor Yellow
    exit 1
}
if (Test-GameRunning $GamePath) { Write-Host 'Please close Spiritfarer first.' -ForegroundColor Yellow; exit 1 }
$log = Join-Path $GamePath 'SpiritfarerArabic_install.log'
if (-not (Test-Path $log)) { Write-Host "No install log found at $log - nothing to uninstall." -ForegroundColor Yellow; exit 1 }

$files = Get-Content $log -Encoding UTF8 | Where-Object { $_ -and -not $_.StartsWith('#') }
$removed = 0
foreach ($rel in $files) {
    $p = Join-Path $GamePath $rel
    if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force; $removed++ }
}
$cfg = Join-Path $GamePath 'BepInEx\config\local.spiritfarer.arabic.cfg'
if (Test-Path $cfg) { Remove-Item $cfg -Force }
$weInstalledBepInEx = $files -contains 'BepInEx\core\BepInEx.dll' -or $files -contains 'BepInEx/core/BepInEx.dll'
if ($weInstalledBepInEx -and -not $KeepBepInEx) {
    # BepInEx came with this mod: also remove what it generated while running
    foreach ($d in 'BepInEx\cache', 'BepInEx\config') {
        $p = Join-Path $GamePath $d
        if (Test-Path $p) { Remove-Item $p -Recurse -Force }
    }
    $p = Join-Path $GamePath 'BepInEx\LogOutput.log'
    if (Test-Path $p) { Remove-Item $p -Force }
}
# remove empty folders: those of the removed files and their parents, and empty BepInEx subfolders (deepest first)
$dirs = $files | ForEach-Object { Split-Path $_ } | Where-Object { $_ } | Sort-Object -Unique
$all = @(foreach ($d in $dirs) { $x = $d; while ($x) { $x; $x = Split-Path $x } })
$bx = Join-Path $GamePath 'BepInEx'
if ($weInstalledBepInEx -and (Test-Path $bx)) { $all += Get-ChildItem $bx -Recurse -Directory -Force | ForEach-Object { $_.FullName.Substring($GamePath.TrimEnd('\').Length + 1) } }
foreach ($d in ($all | Sort-Object -Unique | Sort-Object Length -Descending)) {
    $p = Join-Path $GamePath $d
    if ((Test-Path $p) -and -not (Get-ChildItem $p -Force)) { Remove-Item $p -Force }
}
# restore backed-up originals
$backup = Join-Path $GamePath 'SpiritfarerArabic_backup'
$restored = 0
if (Test-Path $backup) {
    foreach ($f in Get-ChildItem $backup -Recurse -File -Force) {
        $rel = $f.FullName.Substring($backup.Length + 1)
        $dst = Join-Path $GamePath $rel
        New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
        Copy-Item $f.FullName $dst -Force; $restored++
    }
    Remove-Item $backup -Recurse -Force
}
Remove-Item $log -Force
Write-Host "Uninstalled: $removed files removed, $restored original files restored." -ForegroundColor Green
Write-Host 'Tip: Steam > Spiritfarer > Properties > Installed Files > Verify integrity also restores a pristine game.'
