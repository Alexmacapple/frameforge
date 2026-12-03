# Relais FrameForge : exécute dans la session de l'utilisateur les scripts déposés dans C:\Users\Public\ff\jobs.
# S'arrête au fichier stop ou au bout de trois heures.
$base = 'C:\Users\Public\ff'
$jobs = Join-Path $base 'jobs'
New-Item -ItemType Directory -Force -Path $jobs | Out-Null
$fin = (Get-Date).AddHours(3)
Set-Content -Path (Join-Path $base 'relais-vivant.txt') -Value ("demarre " + (Get-Date -Format o)) -Encoding utf8
while ((Get-Date) -lt $fin -and -not (Test-Path (Join-Path $base 'stop'))) {
  Get-ChildItem $jobs -Filter '*.ps1' | Where-Object { $_.Length -gt 0 -and $_.LastWriteTime -lt (Get-Date).AddSeconds(-2) } | Sort-Object Name | ForEach-Object {
    $out = [IO.Path]::ChangeExtension($_.FullName, '.out')
    $code = Get-Content $_.FullName -Raw -Encoding utf8
    Remove-Item $_.FullName
    try { $r = & ([scriptblock]::Create($code)) 2>&1 | Out-String; $r += "`nFIN OK" } catch { $r = "ERREUR " + $_.Exception.Message + "`nFIN ERREUR" }
    Set-Content -Path $out -Value $r -Encoding utf8
  }
  Start-Sleep -Milliseconds 500
}
Set-Content -Path (Join-Path $base 'relais-vivant.txt') -Value ("arrete " + (Get-Date -Format o)) -Encoding utf8
