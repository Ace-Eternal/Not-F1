#requires -Version 7.0
# 2026-12-26 · Codex。默认重建模型和执行几何验证。附加任务由参数显式选择。
[CmdletBinding()]
param(
    [string] $Python = $env:PYTHON,
    [string] $Blender = $env:BLENDER,
    [string] $Chrome = $env:VD_CHROMIUM,
    [switch] $Textures,
    [switch] $Images,
    [switch] $Game,
    [switch] $Publish,
    [switch] $Test,
    [switch] $Package,
    [switch] $Existing
)
$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$top = Split-Path -Parent $base
if (!$Python) {
    $Python = Join-Path $top '.venv/Scripts/python.exe'
    if (!(Test-Path -LiteralPath $Python)) { $Python = 'python' }
}
if (!$Blender) {
    $Blender = 'D:/professional_software/blender/blender.exe'
    if (!(Test-Path -LiteralPath $Blender)) { $Blender = 'blender' }
}
if (!$Chrome) {
    $Chrome = @('C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe') |
        Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
}
$names = @('MAC26_LOD','SAVE','RIG','EXPORT','SPP','WIDTH','PREFIX','DEST','FOLDER','OUT','SHOTS','AERO','STEER','BRAKE','THROTTLE','SERVICE','ROLL','UPSHIFT','DOWNSHIFT','DRAFT','RACE','DETAIL','TEST_ONLY','VD_CHROMIUM','PYTHONUTF8','NODE_PATH')
$initial = @{}
foreach ($key in $names) { $initial[$key] = [Environment]::GetEnvironmentVariable($key) }
function Invoke-Mac26Tool {
    param([string] $Label, [string] $Executable, [string[]] $Arguments, [hashtable] $Settings = @{})
    Write-Host ("MAC-26 / " + $Label)
    $log = Join-Path $base "checks/$Label.log"
    try {
        foreach ($key in $Settings.Keys) { [Environment]::SetEnvironmentVariable($key,[string]$Settings[$key]) }
        & $Executable @Arguments *> $log
        $result = $LASTEXITCODE
        if ($result -ne 0) {
            Get-Content -LiteralPath $log -Tail 24
            throw "任务失败 $Label ($result)"
        }
        Get-Content -LiteralPath $log -Tail 2
    } finally {
        foreach ($key in $Settings.Keys) { Remove-Item -LiteralPath "Env:$key" -ErrorAction SilentlyContinue }
    }
}
function Invoke-Mac26Blender {
    param([string] $Label, [string] $Source, [hashtable] $Settings = @{}, [string[]] $Shots = @())
    $params = @('-b','--factory-startup','--disable-autoexec','--python-exit-code','1')
    if ($Source -in 'check','clearance','render') { $params += 'MAC26.blend' }
    $params += @('-P',"source/$Source.py")
    if ($Shots.Length) { $params += '--'; $params += $Shots }
    Invoke-Mac26Tool $Label $Blender $params $Settings
}
function Invoke-Mac26Browser {
    param([string] $Label, [string] $Script, [string] $Page, [hashtable] $Settings = @{})
    Invoke-Mac26Tool $Label 'node' @('--max-old-space-size=4096',"game/$Script.cjs",$Page) $Settings
}
Push-Location -LiteralPath $base
try {
    foreach ($key in $names) { Remove-Item -LiteralPath "Env:$key" -ErrorAction SilentlyContinue }
    $env:PYTHONUTF8 = '1'
    $env:VD_CHROMIUM = $Chrome
    $env:NODE_PATH = (@((Join-Path $base 'game/node_modules'),$initial['NODE_PATH']) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
    foreach ($dir in 'work','checks','previews','reference','textures') { [void](New-Item -ItemType Directory -Force -Path $dir) }
    if (!$Existing) {
        if ($Textures) {
            Invoke-Mac26Tool 'parts' $Python @('source/parts.py')
            Invoke-Mac26Tool 'maps' $Python @('source/match.py')
            Invoke-Mac26Tool 'textures' $Python @('source/instruments.py')
            Invoke-Mac26Tool 'stamp' $Python @('source/rubber.py')
        } else {
            Invoke-Mac26Tool 'cache' $Python @('source/parts.py','--cache-only')
        }
        Invoke-Mac26Blender 'build' 'build' @{SAVE=1}
        Invoke-Mac26Blender 'check' 'check'
        Invoke-Mac26Blender 'clearance' 'clearance'
        Invoke-Mac26Blender 'export' 'build' @{RIG=0;EXPORT=1}
        Invoke-Mac26Tool 'tangents' $Python @('source/glb_finish.py','MAC26.glb')
        Invoke-Mac26Tool 'geometry' $Python @('source/check_geometry.py')
        Invoke-Mac26Tool 'validate' 'node' @('source/validate.cjs')
    }
    if ($Images) {
        Invoke-Mac26Blender 'beauty' 'render' @{SPP=80} ('Hero:4096 Right:4096 Port:3200 Starboard:3200 Ground:2880 Front:2560 Rear:2560 Rain:2560 Inlet:2560 Carbon:2400 Rim:2560 WheelNut:2200 Service:2560 Disc:2560 Driver:2880 Lid:2400 Halo:2400 Exhaust:2200 Release:2400 HeadOn:2800 TopDeck:3200 Tail:3200 Suspension:2400 Spine:3000 FrontLock:2304 Paddle:2400 Belt:2400 Linkage:2400 Brake:2500' -split ' ')
        Invoke-Mac26Blender 'active' 'render' @{SPP=80;PREFIX='Active';AERO=1} @('Release:2400','Linkage:2400','Rear:2560')
        Invoke-Mac26Blender 'turn' 'render' @{SPP=80;PREFIX='Turn';STEER=-6;UPSHIFT=1} @('Driver:2880','Rim:2560')
        Invoke-Mac26Blender 'before' 'reference' @{WIDTH=2304;SPP=48;OUT='Before';FOLDER='previews'}
        Invoke-Mac26Blender 'after' 'build' @{WIDTH=2304;SPP=48;RIG=0;OUT='After';FOLDER='previews'}
        Invoke-Mac26Blender 'remastered' 'build' @{WIDTH=1440;SPP=18;RIG=0;OUT='Remastered';FOLDER='reference';SHOTS='Hero,Right,Wheel,Cockpit,Tail'}
    }
    if ($Game) {
        Invoke-Mac26Tool 'bake' $Python @('game/prepare.py','work')
        Invoke-Mac26Tool 'pack' 'node' @('game/pack.cjs','work')
        Invoke-Mac26Tool 'unit' 'node' @('game/unit.cjs','work/cadillac_mac26_detail.js')
        Invoke-Mac26Tool 'preview' $Python @('game/install.py')
        Invoke-Mac26Tool 'syntax' 'node' @('--check','work/module.js')
    }
    if ($Publish) {
        Invoke-Mac26Tool 'publish' $Python @('game/install.py','--publish')
    }
    if ($Test) {
        $page = if ($Game -and !$Publish) { '../.mac26-preview.html' } else { '../index.html' }
        Invoke-Mac26Tool 'unit' 'node' @('game/unit.cjs')
        Invoke-Mac26Browser 'smoke' 'check' $page
        Invoke-Mac26Browser 'race' 'check' $page @{RACE=1}
        Invoke-Mac26Browser 'road' 'road' $page
        Invoke-Mac26Browser 'pit' 'pit' $page
        Invoke-Mac26Browser 'lap' 'lap' $page
        Invoke-Mac26Browser 'detail' 'reference' $page @{DETAIL=1}
        if ($page -eq '../index.html') {
            Invoke-Mac26Browser 'entry' 'entry' '../Play/MAC26.html'
            $snapshot = @{wheel='Wheel';straight='Straight';pitService='Pit';double='GP';formation='Pair'}
            foreach ($key in $snapshot.Keys) {
                Copy-Item -LiteralPath "work/game/$key.jpg" -Destination ('previews/Game'+$snapshot[$key]+'.jpg')
            }
            Invoke-Mac26Browser 'gallery' 'gallery' 'index.html'
        }
    }
    if ($Package) {
        if ($Game -and !$Publish) { throw '发布游戏后再打包，以免预览代码与主游戏不一致。' }
        Invoke-Mac26Tool 'package' $Python @('source/package.py')
        Invoke-Mac26Tool 'unpack' $Python @('source/package.py','--unpack')
    }
} finally {
    Pop-Location
    foreach ($key in $names) {
        if ($null -eq $initial[$key]) {
            Remove-Item -LiteralPath "Env:$key" -ErrorAction SilentlyContinue
        } else {
            [Environment]::SetEnvironmentVariable($key,$initial[$key])
        }
    }
}
