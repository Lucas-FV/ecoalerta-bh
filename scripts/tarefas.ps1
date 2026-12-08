# Tarefas do projeto. Uso: powershell -ExecutionPolicy Bypass -File scripts/tarefas.ps1 <tarefa>
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet('demo', 'temporal', 'setup', 'lint', 'test', 'ciclo', 'web', 'up', 'down')]
    [string]$Tarefa
)

$ErrorActionPreference = 'Stop'
$VersaoUv = '0.13.13'
$raiz = Split-Path -Parent $PSScriptRoot
# O vitest falha quando a letra do drive vem em minuscula (terminal do VS Code).
$raiz = $raiz.Substring(0, 1).ToUpper() + $raiz.Substring(1)
$python = Join-Path $raiz '.venv\Scripts\python.exe'
$uv = Join-Path $raiz '.tools\uv\Scripts\uv.exe'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $raiz '.tools\python'

function Invoke-Comando([string]$Programa, [string[]]$Argumentos) {
    & $Programa @Argumentos
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

function Install-Projeto {
    if (-not (Test-Path $uv)) {
        Invoke-Comando 'py' @('-3', '-m', 'venv', '.tools\uv')
        Invoke-Comando '.tools\uv\Scripts\python.exe' @('-m', 'pip', 'install', '-q', "uv==$VersaoUv")
    }
    Invoke-Comando $uv @('python', 'install', '--no-bin', '--no-registry', '3.12')
    Invoke-Comando $uv @('sync', '--locked')
    Invoke-Comando 'npm.cmd' @('--prefix', 'web', 'ci')
}

function Build-Site {
    if (-not ((Test-Path $python) -and (Test-Path 'web\node_modules'))) { Install-Projeto }
    Invoke-Comando 'npm.cmd' @('--prefix', 'web', 'run', 'build')
}

Push-Location $raiz
try {
    switch ($Tarefa) {
        'demo' { Build-Site; Invoke-Comando $python @('-m', 'pipeline.demo') }
        'temporal' { Build-Site; Invoke-Comando $python @('-m', 'pipeline.demo', '--temporal') }
        'setup' { Install-Projeto }
        'lint' { Invoke-Comando $python @('-m', 'ruff', 'check', '.') }
        'test' {
            Invoke-Comando $python @('-m', 'pytest', '-q')
            Invoke-Comando 'npm.cmd' @('--prefix', 'web', 'test')
        }
        'ciclo' { Invoke-Comando $python @('-m', 'pipeline.ciclo') }
        'web' { Invoke-Comando 'npm.cmd' @('--prefix', 'web', 'run', 'dev') }
        'up' { Invoke-Comando 'docker' @('compose', '--env-file', '.env', '-f', 'infra/docker-compose.yml', 'up', '-d', '--wait') }
        'down' { Invoke-Comando 'docker' @('compose', '--env-file', '.env', '-f', 'infra/docker-compose.yml', 'down') }
    }
}
finally { Pop-Location }
