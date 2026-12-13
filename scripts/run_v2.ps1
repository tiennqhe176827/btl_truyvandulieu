param([switch]$EvaluateOnly)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:GRADIO_ANALYTICS_ENABLED = 'False'
Push-Location (Join-Path $PSScriptRoot '..')
try {
    $python = Join-Path (Get-Location) '.venv_ml\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python)) { throw 'Thiếu môi trường .venv_ml' }
    $modules = @('pytest')
    if (-not $EvaluateOnly) {
        $modules += @('src.data.mine_v2','src.training.contrastive','src.training.rerank','src.training.structure','src.training.extend','src.training.finish','src.training.select')
    }
    $modules += @('src.evaluation.v2','src.evaluation.audit_v2','src.evaluation.report_v2','src.evaluation.status_v2','src.demo.verify_v2')
    New-Item -ItemType Directory -Path 'results/v2/logs' -Force | Out-Null
    foreach ($module in $modules) {
        & $python -u -m $module 2>&1 | Tee-Object -FilePath "results/v2/logs/$module.log"
        if ($LASTEXITCODE -ne 0) { throw "Lỗi khi chạy $module" }
    }
} finally {
    Pop-Location
}
