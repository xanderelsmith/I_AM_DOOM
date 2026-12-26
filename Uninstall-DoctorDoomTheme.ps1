<#
.SYNOPSIS
    Removes the Doctor Doom (Latveria) Windows Theme and restores the Windows Default Sound Scheme.
#>

$ErrorActionPreference = "SilentlyContinue"
$ThemesRoot = Join-Path $env:LOCALAPPDATA "Microsoft\Windows\Themes"
$InstallDir = Join-Path $ThemesRoot "DoctorDoom"
$ThemeDest  = Join-Path $ThemesRoot "DoctorDoom.theme"

Write-Host "=== Removing Doctor Doom — Latveria Theme ===" -ForegroundColor Yellow

# Restore Windows Default sound scheme & remove startup/shutdown helpers
Set-ItemProperty -Path "HKCU:\AppEvents\Schemes" -Name "(Default)" -Value ".Default"
Remove-Item -Path "HKCU:\AppEvents\Schemes\Names\DoctorDoom" -Recurse -Force
Remove-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "DoctorDoomLogonSound" -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName "DoctorDoomLogonSound" -Confirm:$false -ErrorAction SilentlyContinue
$DesktopShortcut = Join-Path ([Environment]::GetFolderPath("Desktop")) "Doom Shutdown.lnk"
if (Test-Path $DesktopShortcut) { Remove-Item -Path $DesktopShortcut -Force }

# Restore Windows Default cursors
$CursorReg = "HKCU:\Control Panel\Cursors"
foreach ($role in @("Arrow","Help","AppStarting","Wait","Crosshair","IBeam","NWPen","No","SizeNS","SizeWE","SizeNWSE","SizeNESW","SizeAll","UpArrow","Hand")) {
    Set-ItemProperty -Path $CursorReg -Name $role -Value ""
}
Set-ItemProperty -Path $CursorReg -Name "(Default)" -Value ""
Remove-ItemProperty -Path "HKCU:\Control Panel\Cursors\Schemes" -Name "Doctor Doom (White)" -ErrorAction SilentlyContinue
if (-not ([System.Management.Automation.PSTypeName]'DoomCursorRestore').Type) {
    Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class DoomCursorRestore {
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
}
"@
}
[void][DoomCursorRestore]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x03)

# Remove copied theme files
if (Test-Path $ThemeDest) { Remove-Item -Path $ThemeDest -Force }
if (Test-Path $InstallDir) { Remove-Item -Path $InstallDir -Recurse -Force }

# Open Windows Default Dark theme
$winDark = Join-Path $env:SystemRoot "Resources\Themes\dark.theme"
if (Test-Path $winDark) { Start-Process -FilePath $winDark }

Write-Host "[OK] Doctor Doom theme removed and Windows Default restored." -ForegroundColor Green
