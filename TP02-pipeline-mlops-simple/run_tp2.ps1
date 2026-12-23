$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:PATH = "$PSScriptRoot\.venv\Scripts;$env:PATH"
$env:MLFLOW_TRACKING_URI = 'http://127.0.0.1:5000'
& .\.venv\Scripts\python.exe -m mlflow run . --env-manager local --experiment-name tp2-pipeline
if ($LASTEXITCODE -ne 0) { throw "Pipeline failed: $LASTEXITCODE" }
