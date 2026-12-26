<#
.SYNOPSIS
    Installs and applies the Doctor Doom (Latveria) Windows 10/11 Theme,
    including Wallpapers, Custom Desktop Icons, Dark Emerald Accent, and Sound Scheme.
.DESCRIPTION
    Copies theme assets into %LOCALAPPDATA%\Microsoft\Windows\Themes\DoctorDoom,
    registers the "Doctor Doom (Latveria)" Windows Sound Scheme in HKCU,
    and activates the .theme file.
#>

[CmdletBinding()]
param(
    [switch]$NoApply
)

$ErrorActionPreference = "Stop"
$SourceDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ThemesRoot = Join-Path $env:LOCALAPPDATA "Microsoft\Windows\Themes"
$InstallDir = Join-Path $ThemesRoot "DoctorDoom"
$ThemeDest  = Join-Path $ThemesRoot "DoctorDoom.theme"

Write-Host "=== Installing Doctor Doom — Latveria Windows Theme ===" -ForegroundColor Green

# 1. Copy assets to permanent Windows Themes location
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
foreach ($sub in @("Wallpapers", "Icons", "Sounds", "Cursors")) {
    $src = Join-Path $SourceDir $sub
    $dst = Join-Path $InstallDir $sub
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    Copy-Item -Path (Join-Path $src "*") -Destination $dst -Recurse -Force
}
Copy-Item -Path (Join-Path $SourceDir "DoctorDoom.theme") -Destination $ThemeDest -Force
Write-Host "[OK] Theme assets copied to $InstallDir" -ForegroundColor Cyan

# 2. Register named Windows Sound Scheme ("Doctor Doom (Latveria)")
$SchemeKey = "DoctorDoom"
$SchemeLabel = "Doctor Doom (Latveria)"
$SoundsPath = Join-Path $InstallDir "Sounds"

$SchemeNamePath = "HKCU:\AppEvents\Schemes\Names\$SchemeKey"
New-Item -Path $SchemeNamePath -Force | Out-Null
Set-ItemProperty -Path $SchemeNamePath -Name "(Default)" -Value $SchemeLabel

$DefaultSoundMap = @{
    ".Default"             = "Doom_DefaultBeep.wav"
    "SystemAsterisk"       = "Doom_Asterisk.wav"
    "SystemExclamation"    = "Doom_Exclamation.wav"
    "SystemHand"           = "Doom_CriticalStop.wav"
    "SystemNotification"   = "Doom_Notification.wav"
    "Notification.Default" = "Doom_Notification.wav"
    "DeviceConnect"        = "Doom_DeviceConnect.wav"
    "DeviceDisconnect"     = "Doom_DeviceDisconnect.wav"
    "WindowsLogon"         = "Doom_WindowsLogon.wav"
    "WindowsLogoff"        = "Doom_WindowsLogoff.wav"
    "SystemExit"           = "Doom_WindowsLogoff.wav"
    "WindowsUAC"           = "Doom_WindowsUAC.wav"
}

foreach ($evt in $DefaultSoundMap.Keys) {
    $wav = Join-Path $SoundsPath $DefaultSoundMap[$evt]
    foreach ($subKey in @($SchemeKey, ".Current")) {
        $regPath = "HKCU:\AppEvents\Schemes\Apps\.Default\$evt\$subKey"
        New-Item -Path $regPath -Force | Out-Null
        Set-ItemProperty -Path $regPath -Name "(Default)" -Value $wav
    }
}

# Unhide Logon/Logoff/Exit Windows events in Sound Control Panel (Windows 10/11 hides them by default)
foreach ($lbl in @("WindowsLogon", "WindowsLogoff", "SystemExit")) {
    $lblPath = "HKCU:\AppEvents\EventLabels\$lbl"
    if (Test-Path $lblPath) {
        Set-ItemProperty -Path $lblPath -Name "ExcludeFromCPL" -Value 0 -Type DWord -ErrorAction SilentlyContinue
    }
}

# Enable INSTANT Windows 10/11 Lock Screen / Logon audio via Task Scheduler
$LogonVbs = Join-Path $SoundsPath "Play-DoomLogon.vbs"
$LogonWav = Join-Path $SoundsPath "Doom_WindowsLogon.wav"
if (Test-Path $LogonVbs) {
    Remove-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "DoctorDoomLogonSound" -ErrorAction SilentlyContinue
    $isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    $action   = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "//B `"$LogonVbs`" `"$LogonWav`""
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 1)
    try {
        if ($isAdmin) {
            # Plays right at the Lock Screen / boot completion before desktop loads!
            $trigger   = New-ScheduledTaskTrigger -AtStartup
            $principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
            Register-ScheduledTask -TaskName "DoctorDoomLogonSound" -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
            Write-Host "[OK] Enabled Lock Screen Boot audio (AtStartup as SYSTEM): 'For I am DOOM!'" -ForegroundColor Cyan
        } else {
            $trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
            Register-ScheduledTask -TaskName "DoctorDoomLogonSound" -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
            Write-Host "[OK] Enabled instant Logon audio (AtLogOn). Tip: Run as Admin once to trigger even earlier at the Lock Screen (AtStartup)." -ForegroundColor Cyan
        }
    } catch {
        Set-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "DoctorDoomLogonSound" -Value "wscript.exe //B `"$LogonVbs`" `"$LogonWav`""
        Write-Host "[OK] Enabled Windows Logon voice audio via Startup Run" -ForegroundColor Cyan
    }
}

# Set Castle Doom as the Windows Lock Screen background (shows before desktop loads!)
$LockWall = Join-Path $InstallDir "Wallpapers\01_Castle_Doom_Latveria.jpg"
if (Test-Path $LockWall) {
    try {
        Add-Type -AssemblyName System.Runtime.WindowsRuntime
        [Windows.System.UserProfile.LockScreen, Windows.System.UserProfile, ContentType = WindowsRuntime] | Out-Null
        [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
        $asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
            $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
        })[0]
        $asTaskAction = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
            $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'
        })[0]
        $fileOp = [Windows.Storage.StorageFile]::GetFileFromPathAsync($LockWall)
        $fileTask = $asTaskGeneric.MakeGenericMethod([Windows.Storage.StorageFile]).Invoke($null, @($fileOp))
        $fileTask.Wait()
        $setOp = [Windows.System.UserProfile.LockScreen]::SetImageFileAsync($fileTask.Result)
        $setTask = $asTaskAction.Invoke($null, @($setOp))
        $setTask.Wait()
        Write-Host "[OK] Set Castle Doom as your Windows Lock Screen wallpaper!" -ForegroundColor Cyan
    } catch {
        Write-Host "[INFO] Could not auto-set Lock Screen wallpaper: $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

# Create a 'Doom Shutdown' desktop shortcut so shutdown audio plays cleanly before power-off
$ShutdownVbs = Join-Path $SoundsPath "Doom-Shutdown.vbs"
if (Test-Path $ShutdownVbs) {
    $DesktopDir = [Environment]::GetFolderPath("Desktop")
    $ShortcutPath = Join-Path $DesktopDir "Doom Shutdown.lnk"
    $Wsh = New-Object -ComObject WScript.Shell
    $Sc = $Wsh.CreateShortcut($ShortcutPath)
    $Sc.TargetPath = "wscript.exe"
    $Sc.Arguments = "//B `"$ShutdownVbs`""
    $Sc.IconLocation = (Join-Path $InstallDir "Icons\doom_this_pc.ico")
    $Sc.Description = "Play Doctor Doom sign-off audio and shut down Windows"
    $Sc.Save()
    Write-Host "[OK] Created 'Doom Shutdown' desktop shortcut for full shutdown audio" -ForegroundColor Cyan
}

$ExplorerSoundMap = @{
    "EmptyRecycleBin" = "Doom_EmptyRecycleBin.wav"
    "Navigating"      = "Doom_NavigationStart.wav"
}

foreach ($evt in $ExplorerSoundMap.Keys) {
    $wav = Join-Path $SoundsPath $ExplorerSoundMap[$evt]
    foreach ($subKey in @($SchemeKey, ".Current")) {
        $regPath = "HKCU:\AppEvents\Schemes\Apps\Explorer\$evt\$subKey"
        New-Item -Path $regPath -Force | Out-Null
        Set-ItemProperty -Path $regPath -Name "(Default)" -Value $wav
    }
}

# Set active sound scheme
Set-ItemProperty -Path "HKCU:\AppEvents\Schemes" -Name "(Default)" -Value $SchemeKey
Write-Host "[OK] Registered '$SchemeLabel' Sound Scheme in Windows Registry" -ForegroundColor Cyan

# 3. Register and apply Doctor Doom (White) Mouse Cursor Scheme
$CursorsPath = Join-Path $InstallDir "Cursors"
$CursorMap = [ordered]@{
    "Arrow"       = "doom_arrow.cur"
    "Help"        = "doom_help.cur"
    "AppStarting" = "doom_appstarting.cur"
    "Wait"        = "doom_wait.cur"
    "Crosshair"   = "doom_cross.cur"
    "IBeam"       = "doom_ibeam.cur"
    "NWPen"       = "doom_nwpen.cur"
    "No"          = "doom_no.cur"
    "SizeNS"      = "doom_sizens.cur"
    "SizeWE"      = "doom_sizewe.cur"
    "SizeNWSE"    = "doom_sizenwse.cur"
    "SizeNESW"    = "doom_sizenesw.cur"
    "SizeAll"     = "doom_sizeall.cur"
    "UpArrow"     = "doom_uparrow.cur"
    "Hand"        = "doom_hand.cur"
}

$CursorReg = "HKCU:\Control Panel\Cursors"
$SchemeList = @()
foreach ($role in $CursorMap.Keys) {
    $curFile = Join-Path $CursorsPath $CursorMap[$role]
    Set-ItemProperty -Path $CursorReg -Name $role -Value $curFile
    $SchemeList += $curFile
}
Set-ItemProperty -Path $CursorReg -Name "(Default)" -Value "Doctor Doom (White)"
Set-ItemProperty -Path $CursorReg -Name "Scheme Source" -Value 1 -Type DWord

$CursorSchemesReg = "HKCU:\Control Panel\Cursors\Schemes"
if (-not (Test-Path $CursorSchemesReg)) { New-Item -Path $CursorSchemesReg -Force | Out-Null }
Set-ItemProperty -Path $CursorSchemesReg -Name "Doctor Doom (White)" -Value ($SchemeList -join ",")

# Refresh system cursors immediately via Win32 SystemParametersInfo(SPI_SETCURSORS)
if (-not ([System.Management.Automation.PSTypeName]'DoomCursorRefresh').Type) {
    Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class DoomCursorRefresh {
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
}
"@
}
[void][DoomCursorRefresh]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x03)
Write-Host "[OK] Applied 'Doctor Doom (White)' Mouse Cursor Scheme (15 variants)" -ForegroundColor Cyan

# 4. Apply Dark Mode + Latverian Emerald Accent
$Personalize = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
if (Test-Path $Personalize) {
    Set-ItemProperty -Path $Personalize -Name "AppsUseLightTheme" -Value 0 -Type DWord
    Set-ItemProperty -Path $Personalize -Name "SystemUsesLightTheme" -Value 0 -Type DWord
}

# 4. Launch .theme file so Windows applies wallpaper slideshow, icons, and visual style
if (-not $NoApply) {
    Write-Host "[OK] Activating Doctor Doom theme..." -ForegroundColor Green
    Start-Process -FilePath $ThemeDest
    Start-Sleep -Milliseconds 900
    # Play the Latverian logon fanfare as confirmation
    $logonWav = Join-Path $SoundsPath "Doom_WindowsLogon.wav"
    if (Test-Path $logonWav) {
        (New-Object System.Media.SoundPlayer $logonWav).Play()
    }
}

Write-Host ""
Write-Host "Installation complete! All hail Latveria." -ForegroundColor Green
Write-Host "Bonus Marvel & Doom folder icons are located in: $InstallDir\Icons" -ForegroundColor Gray
