# Daily Czech audio for 45b.cz from NotebookLM, run by the Windows task "45b.cz audio" at 6:30.
#
# 1. Checks the NotebookLM login (tools\audio_keepalive.ps1 keeps it alive every 15 minutes).
# 2. Waits until Grok's dated briefings for Cardano + Midnight and Makro exist (up to 2.5 h).
# 3. Generates the audio (tools\generate_audio.py, which deletes its notebooks afterwards).
# 4. Publishes ONLY today's files, plus audio.json, to the `audio` branch of CardanoG/45b-audio
#    (GitHub Pages). The branch is re-created every time, so older audio and its history disappear.
# 5. Starts the website's Publish workflow, which reads audio.json and adds the players.
#
# Manual use:  powershell -NoProfile -ExecutionPolicy Bypass -File tools\daily_audio.ps1
#   -Day 2026-12-02      a specific day (default: today in Europe/Prague)
#   -From <folder>       publish existing audio from <folder>\<topic>\<day>.m4a, no generation
param([string]$Day = '', [string]$From = '')
$ErrorActionPreference = 'Stop'

$repo = Split-Path -Parent $PSScriptRoot
$audioHome = Join-Path $env:LOCALAPPDATA '45b-notebooklm'
$env:NOTEBOOKLM_HOME = Join-Path $audioHome 'account'
$py = Join-Path $audioHome 'venv\Scripts\python.exe'
$cli = Join-Path $audioHome 'venv\Scripts\notebooklm.exe'
$site = Join-Path $audioHome 'audio-site'
$audioRepo = 'CardanoG/45b-audio'
$remote = "https://github.com/$audioRepo.git"
$base = 'https://cardanog.github.io/45b-audio/'
$author = @('-c', 'user.name=CardanoG', '-c', 'user.email=173097077+CardanoG@users.noreply.github.com')
$topics = [ordered]@{ 'cardano-midnight' = @('x', 'briefing'); 'makro' = @('m', 'briefing\makro') }

Start-Transcript -Path (Join-Path $audioHome 'daily-audio.log') -Append | Out-Null
try {
    Set-Location $repo
    git pull -q --ff-only
    if (-not $Day) {
        $Day = (& $py -B -c "import sys; sys.path.insert(0, 'tools'); import render_news as r; print(r.prague_now().date())").Trim()
    }
    $out = if ($From) { $From } else { Join-Path $audioHome "out\$Day" }

    if (-not $From) {
        & $cli auth refresh --allow-headless --verify 2>&1 | Out-Host
        if ($LASTEXITCODE -ne 0) { throw "The NotebookLM login is not valid. Run: notebooklm login" }

        $deadline = (Get-Date).AddMinutes(150)
        while ($true) {
            $missing = @($topics.Keys | Where-Object { -not (Test-Path (Join-Path $repo ('{0}\{1}.html' -f $topics[$_][1], $Day))) })
            if ($missing.Count -eq 0) { break }
            if ((Get-Date) -gt $deadline) { Write-Warning "Still missing after waiting: $($missing -join ', ')"; break }
            Start-Sleep -Seconds 600
            git pull -q --ff-only
        }
        foreach ($topic in $topics.Keys) {
            & $py -B tools\generate_audio.py --feed $topic --day $Day --output-dir $out
            if ($LASTEXITCODE -ne 0) { Write-Warning "$topic failed with exit code $LASTEXITCODE" }
        }
    }

    $files = [ordered]@{}
    foreach ($topic in $topics.Keys) {
        if (Test-Path (Join-Path $out "$topic\$Day.m4a")) { $files[$topics[$topic][0]] = "$topic/$Day.m4a" }
    }
    if ($files.Count -eq 0) { throw "No audio for $Day" }

    if (Test-Path $site) { Remove-Item -Recurse -Force $site }
    New-Item -ItemType Directory -Force $site | Out-Null
    foreach ($topic in $topics.Keys) {
        $file = Join-Path $out "$topic\$Day.m4a"
        if (Test-Path $file) {
            New-Item -ItemType Directory -Force (Join-Path $site $topic) | Out-Null
            Copy-Item $file (Join-Path $site "$topic\$Day.m4a")
        }
    }
    $utf8 = New-Object Text.UTF8Encoding $false
    [IO.File]::WriteAllText((Join-Path $site '.nojekyll'), '')
    [IO.File]::WriteAllText((Join-Path $site 'README.md'),
        "Today's Czech audio briefings for https://45b.cz. This branch is re-created every day.`n", $utf8)
    $json = [ordered]@{ day = $Day; base = $base; files = $files } | ConvertTo-Json -Compress
    [IO.File]::WriteAllText((Join-Path $site 'audio.json'), $json + "`n", $utf8)

    Push-Location $site
    git init -q -b audio
    git add -A
    git @author commit -q -m "Audio $Day"
    git push -q -f $remote audio
    if ($LASTEXITCODE -ne 0) { throw "Push to $remote failed" }
    Pop-Location

    # Pages needs a rebuild request after a push, then the website must be rendered again to pick up audio.json.
    gh api --method POST "repos/$audioRepo/pages/builds" --silent
    Start-Sleep -Seconds 150
    gh workflow run render-news.yml -R CardanoG/cardano-cesky

    Get-ChildItem (Join-Path $audioHome 'out') -Directory -ErrorAction SilentlyContinue |
        Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-3) } | Remove-Item -Recurse -Force
    Write-Output "Done: $Day $($files.Values -join ', ')"
} finally {
    Stop-Transcript | Out-Null
}
