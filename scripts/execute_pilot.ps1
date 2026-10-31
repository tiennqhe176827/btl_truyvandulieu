$ErrorActionPreference='Stop'; $env:PYTHONUTF8='1'
Set-Location (Join-Path $PSScriptRoot '..')
$TaskPython=Join-Path (Get-Location) '.venv_ml\Scripts\python.exe'
New-Item -ItemType Directory -Force results/logs | Out-Null
function Run-Stage([string]$Name,[string[]]$Arguments) {
    & $TaskPython @Arguments > "results/logs/$Name.log" 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Failed stage $Name. Inspect results/logs/$Name.log" }
}
Run-Stage 'baseline_dense' @('-m','src.evaluation.run','--methods','E2')
Run-Stage 'random' @('-m','src.training.train','--arm','random')
Run-Stage 'hard' @('-m','src.training.train','--arm','hard')
Run-Stage 'final_evaluation' @('-m','src.evaluation.run','--methods','E3','E4','E5','E6')
Run-Stage 'analysis' @('-m','src.evaluation.analyze')
