$WshShell = New-Object -comObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$HOME\Desktop\SuperDimmer.lnk")
$Shortcut.TargetPath = "C:\Users\user\.gemini\antigravity\scratch\SuperDimmer.pyw"
$Shortcut.IconLocation = "shell32.dll,44"
$Shortcut.Save()
