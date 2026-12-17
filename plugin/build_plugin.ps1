# 编译 YandereZhNgui 插件（需要 .NET Framework 自带 csc.exe，C# 5）
param([string]$GameDir = "D:\YandereSimLauncher\YandereSimulator")
$ErrorActionPreference = 'Stop'
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$m = Join-Path $GameDir 'YandereSimulator_Data\Managed'
$c = Join-Path $GameDir 'BepInEx\core'
& $csc /nologo /target:library /out:YandereZhNgui.dll `
    "/r:$c\BepInEx.dll" "/r:$m\UnityEngine.dll" "/r:$m\UnityEngine.CoreModule.dll" `
    "/r:$m\Assembly-CSharp.dll" "/r:$m\netstandard.dll" (Join-Path $PSScriptRoot 'ZhNgui.cs')
if ($LASTEXITCODE -eq 0) { Copy-Item YandereZhNgui.dll (Join-Path $GameDir 'BepInEx\plugins\YandereZhNgui.dll') -Force; "built + installed" }
