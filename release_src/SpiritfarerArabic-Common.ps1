# Shared helpers for the Spiritfarer Arabic install scripts.
function Find-Game {
    $roots = @()
    foreach ($k in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam', 'HKLM:\SOFTWARE\Valve\Steam') {
        $p = Get-ItemProperty $k -ErrorAction SilentlyContinue
        if ($p.SteamPath) { $roots += $p.SteamPath }
        if ($p.InstallPath) { $roots += $p.InstallPath }
    }
    $libs = @()
    foreach ($r in ($roots | Select-Object -Unique)) {
        $libs += $r
        $vdf = Join-Path $r 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            foreach ($m in Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"') { $libs += ($m.Matches[0].Groups[1].Value -replace '\\\\', '\') }
        }
    }
    foreach ($l in ($libs | Select-Object -Unique)) {
        $acf = Join-Path $l 'steamapps\appmanifest_972660.acf'
        if (Test-Path $acf) {
            $dir = (Select-String -Path $acf -Pattern '"installdir"\s+"([^"]+)"').Matches[0].Groups[1].Value
            $g = Join-Path $l "steamapps\common\$dir"
            if (Test-Path (Join-Path $g 'Spiritfarer.exe')) { return $g }
        }
    }
    return $null
}

function Test-GameRunning([string]$Game) {
    $full = (Resolve-Path $Game).Path.TrimEnd('') + ''
    foreach ($pr in Get-Process -Name Spiritfarer -ErrorAction SilentlyContinue) {
        $exe = $null; try { $exe = $pr.Path } catch {}
        if (-not $exe -or $exe.StartsWith($full, [StringComparison]::OrdinalIgnoreCase)) { return $true }
    }
    return $false
}
