param([switch]$Acquire, [string]$Config='configs/pilot.yaml')
$ErrorActionPreference='Stop'; $env:PYTHONUTF8='1'
Set-Location (Join-Path $PSScriptRoot '..')
$TaskPython=Join-Path (Get-Location) '.venv_ml\Scripts\python.exe'
New-Item -ItemType Directory -Force results/logs | Out-Null
function Invoke-Step([string]$Name,[string[]]$Arguments) {
    & $TaskPython @Arguments 2>&1 | Tee-Object -FilePath "results/logs/$Name.log"
    if ($LASTEXITCODE -ne 0) { throw "Lỗi ở bước $Name" }
}
Invoke-Step 'tests' @('-m','pytest','-q')
if ($Acquire) { Invoke-Step 'acquire' @('-m','src.data.acquire','--train','1500','--dev','500','--max-mib','1024') }
Invoke-Step 'prepare' @('-m','src.data.prepare')
Invoke-Step 'models' @('scripts/download_models.py')
Invoke-Step 'baselines' @('-m','src.evaluation.run','--methods','E1','E2')
Invoke-Step 'negatives' @('-m','src.data.negatives')
Invoke-Step 'train_random' @('-m','src.training.train','--arm','random','--config',$Config)
Invoke-Step 'train_hard' @('-m','src.training.train','--arm','hard','--config',$Config)
Invoke-Step 'evaluate' @('-m','src.evaluation.run','--methods','E3','E4','E5','E6')
Invoke-Step 'analysis' @('-m','src.evaluation.analyze')
