# Instalador do eleva-video-edit-skills (Windows PowerShell 5.1+)
# Uso (dentro da pasta do repositório):  powershell -ExecutionPolicy Bypass -File .\instalar.ps1
# O que faz: liga as skills ao Claude Code e, se você quiser, já escolhe a pasta base.
# O resto (Python, WhisperX, Remotion, sons) o /editar confere e instala com o seu "sim", no primeiro uso.
# Não apaga nada: skill com o mesmo nome que já existir é renomeada para <nome>.antiga-<data>.

$ErrorActionPreference = "Stop"
$Sistema = Split-Path -Parent $MyInvocation.MyCommand.Path
$Skills = Join-Path $env:USERPROFILE ".claude\skills"
$Hoje = Get-Date -Format "yyyyMMdd-HHmm"
Write-Host "Sistema: $Sistema"

# 1. Programas (só confere)
foreach ($p in @("py", "ffmpeg", "node", "git")) {
    if (Get-Command $p -ErrorAction SilentlyContinue) { Write-Host "  ok     $p" }
    else { Write-Host "  FALTA  $p  (o /editar explica como instalar)" -ForegroundColor Yellow }
}

# 2. Skills: atalhos (junções) em ~/.claude/skills
if (-not (Test-Path $Skills)) { New-Item -ItemType Directory -Path $Skills | Out-Null }
Get-ChildItem (Join-Path $Sistema "skills") -Directory | ForEach-Object {
    $destino = Join-Path $Skills $_.Name
    if (Test-Path $destino) {
        $item = Get-Item $destino -Force
        if ($item.LinkType -eq "Junction" -and $item.Target -contains $_.FullName) { Write-Host "  ok     $($_.Name)"; return }
        Rename-Item $destino "$($_.Name).antiga-$Hoje"
        Write-Host "  guardada a antiga: $($_.Name).antiga-$Hoje"
    }
    New-Item -ItemType Junction -Path $destino -Target $_.FullName | Out-Null
    Write-Host "  ligada $($_.Name)"
}

# 3. Pasta base (opcional agora; o /editar pergunta se faltar)
$padrao = Split-Path -Parent $Sistema
if ((Split-Path -Leaf $Sistema) -ne "_sistema") { $padrao = Join-Path $padrao "EDICAO-ELEVA" }
$base = Read-Host "Pasta base dos vídeos (Enter = $padrao; 'depois' = deixar para o /editar)"
if ($base -ne "depois") {
    if (-not $base) { $base = $padrao }
    & py -3 (Join-Path $Sistema "scripts\primeiro_uso.py") configurar "$base"
}

Write-Host ""
Write-Host "Pronto. Abra o Claude Code de novo e digite /editar." -ForegroundColor Green
Write-Host "No primeiro uso ele confere o que falta (WhisperX, Remotion, sons) e instala com o seu 'sim'."
