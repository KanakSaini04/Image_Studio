Set ws = CreateObject("WScript.Shell")
ws.Run """C:\Paper_cut\.venv\Scripts\python.exe"" ""C:\Image_Studio\dashboard.py""", 0, False
WScript.Sleep 1200
ws.Run "http://localhost:8090", 1, False
