$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Invoke-CheckedProgram {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed with exit code $LASTEXITCODE" }
}
$env:OPENBLAS_NUM_THREADS = "1"
if (!(Test-Path .venv/Scripts/python.exe)) { Invoke-CheckedProgram python @("-m","venv",".venv") }
$python = ".venv/Scripts/python.exe"
Invoke-CheckedProgram $python @("-m","pip","install","-r","requirements.txt")
Invoke-CheckedProgram $python @("api/catalog.py")
Invoke-CheckedProgram $python @("api/model.py")
Invoke-CheckedProgram $python @("-c","from api.main import app; import json; open('openapi.json','w').write(json.dumps(app.openapi()))")
Invoke-CheckedProgram "node_modules/.bin/openapi-typescript.cmd" @("openapi.json","-o","web/schema.ts")
Invoke-CheckedProgram npm.cmd @("run","build")
