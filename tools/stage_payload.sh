#!/bin/bash
# Assemble build/payload: exactly the files the installer adds to the game folder.
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"
P="$R/build/payload"
rm -rf "$P"; mkdir -p "$P/BepInEx/plugins/SpiritfarerArabic" "$P/Spiritfarer_Data/StreamingAssets/locale"
B="$R/downloads/bepinex/extracted"  # BepInEx_win_x64_5.4.23.6.zip from github.com/BepInEx/BepInEx/releases, extracted here
cp "$B/winhttp.dll" "$B/doorstop_config.ini" "$B/.doorstop_version" "$P/"
cp -r "$B/BepInEx/core" "$P/BepInEx/"
D="$P/BepInEx/plugins/SpiritfarerArabic"
cp "$R/src/SpiritfarerArabic/bin/Release/SpiritfarerArabic.dll" "$D/"
cp "$R/build/font/arabic_forms.txt" "$R"/build/font/NotoNaskhArabic-*.atlas "$R"/build/font/NotoNaskhArabic-*.tsv "$D/"
cp "$R/release_src/licenses/NotoNaskhArabic-OFL.txt" "$D/"
cp -r "$R/build/locale/ar" "$P/Spiritfarer_Data/StreamingAssets/locale/ar"
echo "payload: $(find "$P" -type f | wc -l) files"
