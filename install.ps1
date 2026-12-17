# 把 patch 内容复制到 Yandere Simulator 游戏目录
param(
    [Parameter(Mandatory=$true)][string]$GameDir
)
$ErrorActionPreference = 'Stop'
$patch = Join-Path $PSScriptRoot 'patch'
if (-not (Test-Path $patch)) { throw "patch folder not found: $patch" }
if (-not (Test-Path $GameDir)) { throw "GameDir not found: $GameDir" }
Copy-Item -Path (Join-Path $patch '*') -Destination $GameDir -Recurse -Force
Write-Host "installed to $GameDir"
Write-Host "run the game; if antivirus blocks winhttp.dll, allow it (BepInEx Doorstop)."
