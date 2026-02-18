# Read .pypirc from project and run twine upload (so token stays in project, gitignored)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $root ".pypirc"))) { $root = (Get-Location).Path }
$pypirc = Join-Path $root ".pypirc"
if (-not (Test-Path $pypirc)) {
    Write-Error ".pypirc not found in $root. Create it with [pypi] username = __token__ password = YOUR_TOKEN"
}
$content = Get-Content $pypirc -Raw
if ($content -match 'password\s*=\s*(.+)') {
    $env:TWINE_USERNAME = "__token__"
    $env:TWINE_PASSWORD = ($Matches[1].Trim())
    Set-Location $root
    python -m twine upload dist/*
} else {
    Write-Error ".pypirc must contain a line: password = YOUR_PYPI_TOKEN"
}
