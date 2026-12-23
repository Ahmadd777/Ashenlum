# Turns a sheet written by the art scripts into a transparent PNG, with the browser already on the machine.
param([string]$Html, [string]$Png, [int]$Width, [int]$Height, [double]$Scale = 1)
$chrome = @("C:\Program Files\Google\Chrome\Application\chrome.exe", "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
$profileDir = Join-Path $env:TEMP "ashenlum-art-$PID"
$url = "file:///" + ((Resolve-Path $Html).Path -replace '\\', '/')
if (Test-Path $Png) { Remove-Item $Png }
$dir = Split-Path $Png; if ($dir) { New-Item -ItemType Directory -Force $dir | Out-Null }
$full = [IO.Path]::GetFullPath((Join-Path (Get-Location) $Png)); if ([IO.Path]::IsPathRooted($Png)) { $full = $Png }
# A profile of its own each time and a limit: one stuck browser must not hold up the next picture.
$p = Start-Process -PassThru -WindowStyle Hidden $chrome -ArgumentList "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--user-data-dir=`"$profileDir`"", "--default-background-color=00000000", "--force-device-scale-factor=$Scale", "--window-size=$Width,$Height", "--screenshot=`"$full`"", "`"$url`""
if (-not $p.WaitForExit(60000)) { taskkill /PID $p.Id /T /F | Out-Null }
Remove-Item -Recurse -Force $profileDir -ErrorAction SilentlyContinue
if (Test-Path $full) { py -3 (Join-Path $PSScriptRoot "pad.py") $full; "{0} {1:n0} KB" -f $Png, ((Get-Item $full).Length / 1KB) } else { throw "render failed: $Html" }