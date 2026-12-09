param(
  [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

& $Python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $Python -m pip install .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $Python -c "import spec_workflow_mcp; print('spec_workflow_mcp installed')"
exit $LASTEXITCODE
