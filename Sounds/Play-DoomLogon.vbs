' Plays Doctor Doom Logon WAV immediately via native WMPlayer (accepts explicit path for SYSTEM AtStartup)
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
If WScript.Arguments.Count > 0 Then
    wav = WScript.Arguments(0)
Else
    wav = sh.ExpandEnvironmentStrings("%LOCALAPPDATA%\Microsoft\Windows\Themes\DoctorDoom\Sounds\Doom_WindowsLogon.wav")
End If
If fso.FileExists(wav) Then
    Set wmp = CreateObject("WMPlayer.OCX.7")
    wmp.settings.volume = 100
    wmp.URL = wav
    wmp.controls.play
    Dim waited
    waited = 0
    Do While wmp.playState <> 3 And waited < 3000
        WScript.Sleep 50
        waited = waited + 50
    Loop
    Do While wmp.playState = 3 And waited < 18000
        WScript.Sleep 100
        waited = waited + 100
    Loop
    wmp.close
End If
