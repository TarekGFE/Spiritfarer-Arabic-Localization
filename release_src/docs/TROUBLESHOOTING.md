# Troubleshooting

**The installer says Spiritfarer was not found.**
Pass the folder that contains `Spiritfarer.exe`: `-GamePath "...\steamapps\common\Kami"`. Steam names the folder `Kami`.

**"Running scripts is disabled on this system".**
Start the script with `powershell -ExecutionPolicy Bypass -File .\Install-SpiritfarerArabic.ps1`. This applies to that one run only.

**العربية is missing from the language list.**
Check that `Spiritfarer_Data\StreamingAssets\locale\ar\info.json` exists. The game lists every folder in `locale` that has an `info.json`.

**Arabic appears as boxes, or as separate unconnected letters.**
The plugin did not load. Check that `winhttp.dll`, `doorstop_config.ini` and the `BepInEx` folder are next to `Spiritfarer.exe`. Then look in `BepInEx\LogOutput.log` for `Spiritfarer Arabic 1.0.0 loaded` and `Arabic font ... ready`. Antivirus software sometimes quarantines `winhttp.dll`.

**Arabic letters look too small, too big, or sit too high or too low.**
Edit `BepInEx\config\local.spiritfarer.arabic.cfg` (created on the first launch). Change `ArabicGlyphScale` (default 1.2) or `ArabicBaselineShift` (default 0.06), then restart the game.

**After a game update the text is English or broken.**
An update can replace game files, but it does not remove the mod. If an update adds new lines, those lines show in English until the mod is updated. Re-run the installer after updating.

**I want the original game back.**
Run `Uninstall-SpiritfarerArabic.ps1`, or use Steam → Spiritfarer → Properties → Installed Files → Verify integrity.
