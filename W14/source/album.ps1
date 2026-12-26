# Codex · 2026-12-26。只由本车本地原片生成页面缩略图。保留原片与比较图。
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../previews')).Path
$out = Join-Path $root 'album'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$poster = Join-Path $root 'Garage.jpg'
$hero = Join-Path $root 'Hero.png'
if (!(Test-Path -LiteralPath $poster) -or ((Get-Item -LiteralPath $hero).LastWriteTime -gt (Get-Item -LiteralPath $poster).LastWriteTime)) {
    & ffmpeg -loglevel error -y -threads 2 -i $hero -vf 'scale=2048:-1:flags=lanczos' -q:v 2 -frames:v 1 $poster
    if ($LASTEXITCODE -ne 0) { throw "Garage.jpg" }
}
foreach ($set in @('render','game')) {
    $list = if ($set -eq 'render') {
        Get-ChildItem -LiteralPath $root -Filter '*.png' -File
    } else {
        Get-ChildItem -LiteralPath (Join-Path $root 'game') -Filter '*.jpg' -File
    }
    foreach ($file in $list) {
        $dest = Join-Path $out ($set + '-' + $file.BaseName + '.webp')
        if ((Test-Path -LiteralPath $dest) -and ((Get-Item -LiteralPath $dest).LastWriteTime -ge $file.LastWriteTime)) { continue }
        & ffmpeg -loglevel error -y -threads 2 -i $file.FullName -vf 'scale=864:-1:flags=lanczos' -frames:v 1 -c:v libwebp -quality 87 -compression_level 4 $dest
        if ($LASTEXITCODE -ne 0) { throw $dest }
    }
    Write-Output "$set $($list.Count) previews"
}
