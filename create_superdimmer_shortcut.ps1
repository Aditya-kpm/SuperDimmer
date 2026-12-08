$targetScript = Join-Path $PSScriptRoot "UltraDimToggle.pyw"
$pythonw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $pythonw) { $pythonw = "pythonw.exe" }

$WshShell = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath("Desktop")
$Shortcut = $WshShell.CreateShortcut((Join-Path $desktop "SuperDimmer Toggle.lnk"))
$Shortcut.TargetPath = $pythonw
$Shortcut.Arguments = "`"$targetScript`""
$Shortcut.WorkingDirectory = $PSScriptRoot
$Shortcut.Description = "Toggle Ultra-Dim screen brightness"
$Shortcut.Save()
Write-Host "Created shortcut on Desktop -> $targetScript"
