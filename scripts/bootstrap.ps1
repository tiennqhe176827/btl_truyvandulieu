param([string]$PythonPath='python', [switch]$CpuOnly)
$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
Set-Location (Join-Path $PSScriptRoot '..')
if (-not (Test-Path '.venv_ml\Scripts\python.exe')) {
    & $PythonPath -m venv .venv_ml
    if ($LASTEXITCODE -ne 0) { throw 'Cần Python 3.12 64-bit. Dùng -PythonPath để chỉ định python.exe.' }
}
$TaskPython=Join-Path (Get-Location) '.venv_ml\Scripts\python.exe'
if (-not $CpuOnly) {
    & $TaskPython -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cu124
    if ($LASTEXITCODE -ne 0) { throw 'Tải CUDA wheel thất bại. Xem README mục kết nối mạng và mirror chính thức download-r2.pytorch.org.' }
}
& $TaskPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Cài thư viện thất bại' }
& $TaskPython scripts/inspect_environment.py
& $TaskPython -m pytest -q
