Set WshShell = CreateObject("WScript.Shell")
strPath = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
WshShell.CurrentDirectory = strPath
' Arranca el servidor Rust oculto (0 = sin ventana)
WshShell.Run """" & strPath & "\radar-chat.exe""", 0, False
WScript.Sleep 600
' Abre la interfaz en modo ventana de escritorio (sin barra de navegador)
WshShell.Run "msedge.exe --app=http://127.0.0.1:3000", 1, False
