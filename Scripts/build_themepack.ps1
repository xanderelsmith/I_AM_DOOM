<#
.SYNOPSIS
    Packages the Doctor Doom theme into a self-contained Windows .deskthemepack (CAB archive)
    using Windows' built-in makecab.exe.
#>

$ErrorActionPreference = "Stop"
$BaseDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$StageDir = Join-Path $env:TEMP "DoctorDoomPackStage"
if (Test-Path $StageDir) { Remove-Item $StageDir -Recurse -Force }
New-Item -ItemType Directory -Force -Path $StageDir | Out-Null

# Create relative-path .theme file for .deskthemepack CAB
$PackTheme = @"
[Theme]
DisplayName=Doctor Doom — Latveria
ThemeId={D00A1A7E-5E10-4D00-A110-1A7BE71A0001}

[CLSID\{20D04FE0-3AEA-1069-A2D8-08002B30309D}\DefaultIcon]
DefaultValue=Icons\doom_this_pc.ico

[CLSID\{59031A47-3F72-44A7-89C5-5595FE6B30EE}\DefaultIcon]
DefaultValue=Icons\doom_user_files.ico

[CLSID\{F02C1A0D-BE21-4350-88B0-7367FC96EF3C}\DefaultIcon]
DefaultValue=Icons\doom_network.ico

[CLSID\{645FF040-5081-101B-9F08-00AA002F954E}\DefaultIcon]
Full=Icons\doom_recycle_full.ico
Empty=Icons\doom_recycle_empty.ico

[Control Panel\Desktop]
Wallpaper=DesktopBackground\01_Castle_Doom_Latveria.jpg
TileWallpaper=0
WallpaperStyle=10
Pattern=

[Slideshow]
Interval=1800000
Shuffle=1
ImagesRootPath=DesktopBackground

[Control Panel\Colors]
Background=6 12 9
Hilight=20 122 62
HilightText=240 248 242

[VisualStyles]
Path=%ResourceDir%\Themes\Aero\Aero.msstyles
ColorStyle=NormalColor
Size=NormalSize
AutoColorization=0
ColorizationColor=0XC4147A3E
VisualStyleVersion=10
SystemMode=Dark
AppMode=Dark

[Control Panel\Cursors]
AppStarting=Cursors\doom_appstarting.cur
Arrow=Cursors\doom_arrow.cur
Crosshair=Cursors\doom_cross.cur
Hand=Cursors\doom_hand.cur
Help=Cursors\doom_help.cur
IBeam=Cursors\doom_ibeam.cur
No=Cursors\doom_no.cur
NWPen=Cursors\doom_nwpen.cur
SizeAll=Cursors\doom_sizeall.cur
SizeNESW=Cursors\doom_sizenesw.cur
SizeNS=Cursors\doom_sizens.cur
SizeNWSE=Cursors\doom_sizenwse.cur
SizeWE=Cursors\doom_sizewe.cur
UpArrow=Cursors\doom_uparrow.cur
Wait=Cursors\doom_wait.cur
DefaultValue=Doctor Doom (White)

[Sounds]
SchemeName=Doctor Doom (Latveria)

[AppEvents\Schemes\Apps\.Default\WindowsLogon\.Current]
DefaultValue=Sounds\Doom_WindowsLogon.wav

[AppEvents\Schemes\Apps\.Default\WindowsLogoff\.Current]
DefaultValue=Sounds\Doom_WindowsLogoff.wav

[AppEvents\Schemes\Apps\.Default\Notification.Default\.Current]
DefaultValue=Sounds\Doom_Notification.wav

[AppEvents\Schemes\Apps\.Default\.Default\.Current]
DefaultValue=Sounds\Doom_DefaultBeep.wav

[AppEvents\Schemes\Apps\.Default\SystemAsterisk\.Current]
DefaultValue=Sounds\Doom_Asterisk.wav

[AppEvents\Schemes\Apps\.Default\SystemExclamation\.Current]
DefaultValue=Sounds\Doom_Exclamation.wav

[AppEvents\Schemes\Apps\.Default\SystemHand\.Current]
DefaultValue=Sounds\Doom_CriticalStop.wav

[AppEvents\Schemes\Apps\.Default\DeviceConnect\.Current]
DefaultValue=Sounds\Doom_DeviceConnect.wav

[AppEvents\Schemes\Apps\.Default\DeviceDisconnect\.Current]
DefaultValue=Sounds\Doom_DeviceDisconnect.wav

[AppEvents\Schemes\Apps\.Default\WindowsUAC\.Current]
DefaultValue=Sounds\Doom_WindowsUAC.wav

[AppEvents\Schemes\Apps\Explorer\EmptyRecycleBin\.Current]
DefaultValue=Sounds\Doom_EmptyRecycleBin.wav

[AppEvents\Schemes\Apps\Explorer\Navigating\.Current]
DefaultValue=Sounds\Doom_NavigationStart.wav

[MasterThemeSelector]
MTSM=RJSPBS
"@

$PackThemePath = Join-Path $StageDir "DoctorDoom.theme"
[System.IO.File]::WriteAllText($PackThemePath, $PackTheme, [System.Text.Encoding]::Unicode)

# Build MakeCAB DDF directive file
$DdfPath = Join-Path $StageDir "DoctorDoom.ddf"
$DdfLines = @(
    ".OPTION EXPLICIT",
    ".Set CabinetNameTemplate=DoctorDoom-Latveria.deskthemepack",
    ".Set DiskDirectoryTemplate=$BaseDir",
    ".Set CompressionType=MSZIP",
    ".Set Cabinet=on",
    ".Set Compress=on",
    ".Set MaxDiskSize=0",
    ".Set DestinationDir=",
    "`"$PackThemePath`" `"DoctorDoom.theme`"",
    ".Set DestinationDir=DesktopBackground"
)

Get-ChildItem -Path (Join-Path $BaseDir "Wallpapers") -File | ForEach-Object {
    $DdfLines += "`"$($_.FullName)`" `"$($_.Name)`""
}

$DdfLines += ".Set DestinationDir=Icons"
Get-ChildItem -Path (Join-Path $BaseDir "Icons") -Filter "*.ico" -File | ForEach-Object {
    $DdfLines += "`"$($_.FullName)`" `"$($_.Name)`""
}

$DdfLines += ".Set DestinationDir=Sounds"
Get-ChildItem -Path (Join-Path $BaseDir "Sounds") -Filter "*.wav" -File | ForEach-Object {
    $DdfLines += "`"$($_.FullName)`" `"$($_.Name)`""
}

$DdfLines += ".Set DestinationDir=Cursors"
Get-ChildItem -Path (Join-Path $BaseDir "Cursors") -Filter "*.cur" -File | ForEach-Object {
    $DdfLines += "`"$($_.FullName)`" `"$($_.Name)`""
}

[System.IO.File]::WriteAllLines($DdfPath, $DdfLines, [System.Text.Encoding]::ASCII)

Push-Location $StageDir
try {
    & makecab.exe /V1 /F "$DdfPath"
    if ($LASTEXITCODE -ne 0) { throw "makecab failed with exit code $LASTEXITCODE" }
} finally {
    Pop-Location
    Remove-Item $StageDir -Recurse -Force -ErrorAction SilentlyContinue
}

$outPack = Join-Path $BaseDir "DoctorDoom-Latveria.deskthemepack"
$sizeMB = [math]::Round((Get-Item $outPack).Length / 1MB, 2)
Write-Host "[OK] Built $outPack ($sizeMB MB)" -ForegroundColor Green
