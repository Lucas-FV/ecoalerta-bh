# Tarefas do projeto. Uso: powershell -ExecutionPolicy Bypass -File scripts/tarefas.ps1 <tarefa>
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet('setup', 'lint', 'test', 'ciclo', 'treino', 'avaliacao', 'web', 'e2e', 'up', 'down')]
    [string]$Tarefa
)

$ErrorActionPreference = 'Stop'
$VersaoUv = '0.13.13'
$raiz = Split-Path -Parent $PSScriptRoot
$python = Join-Path $raiz '.venv\Scripts\python.exe'
$uv = Join-Path $raiz '.tools\uv\Scripts\uv.exe'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $raiz '.tools\python'

function Invoke-Comando([string]$Programa, [string[]]$Argumentos) {
    & $Programa @Argumentos
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

function Invoke-Modulo([string]$Modulo, [string]$Arquivo) {
    if (-not (Test-Path $Arquivo)) {
        Write-Host "Tarefa '$Tarefa' ainda sem c$([char]0xF3)digo: falta $Arquivo"
        exit 1
    }
    Invoke-Comando $python @('-m', $Modulo)
}

function Assert-Web {
    if (-not (Test-Path 'web\package.json')) {
        Write-Host "Tarefa '$Tarefa' ainda sem c$([char]0xF3)digo: falta web\package.json"
        exit 1
    }
}

Push-Location $raiz
try {
    switch ($Tarefa) {
        'setup' {
            if (-not (Test-Path $uv)) {
                Invoke-Comando 'py' @('-3', '-m', 'venv', '.tools\uv')
                Invoke-Comando '.tools\uv\Scripts\python.exe' @('-m', 'pip', 'install', '-q', "uv==$VersaoUv")
            }
            Invoke-Comando $uv @('python', 'install', '--no-bin', '--no-registry', '3.12')
            Invoke-Comando $uv @('sync', '--locked')
            if (Test-Path 'web\package-lock.json') { Invoke-Comando 'npm.cmd' @('--prefix', 'web', 'ci') }
        }
        'lint' { Invoke-Comando $python @('-m', 'ruff', 'check', '.') }
        'test' { Invoke-Comando $python @('-m', 'pytest', '--cov=ecoalerta', '--cov-report=term-missing') }
        'ciclo' { Invoke-Modulo 'pipeline.ciclo' 'pipeline\ciclo.py' }
        'treino' { Invoke-Modulo 'model.treino' 'model\treino.py' }
        'avaliacao' { Invoke-Modulo 'model.avaliacao' 'model\avaliacao.py' }
        'web' { Assert-Web; Invoke-Comando 'npm.cmd' @('--prefix', 'web', 'run', 'dev') }
        'e2e' { Assert-Web; Invoke-Comando 'npm.cmd' @('--prefix', 'web', 'run', 'e2e') }
        'up' { Invoke-Comando 'docker' @('compose', '--env-file', '.env', '-f', 'infra/docker-compose.yml', 'up', '-d', '--wait') }
        'down' { Invoke-Comando 'docker' @('compose', '--env-file', '.env', '-f', 'infra/docker-compose.yml', 'down') }
    }
}
finally { Pop-Location }
