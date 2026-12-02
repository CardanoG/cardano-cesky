# Keeps the NotebookLM login alive. Run every 15 minutes by the Windows task "45b.cz audio keepalive".
# Google invalidates an idle NotebookLM session within about half an hour unless its cookies are refreshed.
# Exit code 0 = login is valid. If it is not, run:  notebooklm login   (see tools\daily_audio.ps1)
$ErrorActionPreference = 'Continue'
$audioHome = Join-Path $env:LOCALAPPDATA '45b-notebooklm'
$env:NOTEBOOKLM_HOME = Join-Path $audioHome 'account'
$cli = Join-Path $audioHome 'venv\Scripts\notebooklm.exe'
$log = Join-Path $audioHome 'keepalive.log'
$text = & $cli auth refresh --allow-headless --verify 2>&1 | Out-String
$code = $LASTEXITCODE
"{0:yyyy-MM-dd HH:mm:ss} exit={1}" -f (Get-Date), $code | Add-Content -Path $log -Encoding utf8
if ($code -ne 0) { ($text.Trim() -split "`n" | Select-Object -Last 3) | Add-Content -Path $log -Encoding utf8 }
# Keep the log short.
if ((Test-Path $log) -and (Get-Item $log).Length -gt 200KB) { Get-Content $log -Tail 300 | Set-Content $log -Encoding utf8 }
exit $code
