' Plays Doctor Doom sign-off WAV immediately via native WMPlayer, then shuts down Windows cleanly
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
wav = sh.ExpandEnvironmentStrings("%LOCALAPPDATA%\Microsoft\Windows\Themes\DoctorDoom\Sounds\Doom_WindowsLogoff.wav")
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
    Do While wmp.playState = 3 And waited < 15000
        WScript.Sleep 100
        waited = waited + 100
    Loop
    wmp.close
End If
sh.Run "shutdown.exe /s /t 0", 0, False
