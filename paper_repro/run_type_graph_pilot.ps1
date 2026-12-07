$ErrorActionPreference = 'Stop'
$env:PYTHONIOENCODING = 'utf-8'
$root = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $root
$python = Join-Path $root '.venv/Scripts/python.exe'
$evidence = Join-Path $PSScriptRoot 'evidence/type-graph'
$logs = Join-Path $PSScriptRoot 'runs/type-graph'
function Invoke-Probe([string]$logName, [string[]]$Arguments) {
    $dest = Join-Path $logs "$logName.log"
    $proc = Start-Process -FilePath $python -ArgumentList $Arguments -WorkingDirectory $root -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput $dest -RedirectStandardError (Join-Path $logs "$logName.err")
    if ($proc.ExitCode -ne 0) { throw "$logName exited with code $($proc.ExitCode)" }
}
foreach ($arm in 'A','B','C','recode') {
    if (!(Test-Path -LiteralPath (Join-Path $evidence "fold1-$arm.json"))) {
        Invoke-Probe "train-$arm" @('-u','-B','paper_repro/probe_type_graph.py',$arm)
    }
    Invoke-Probe "summary-$arm" @('-B','paper_repro/score_type_graph.py','summary')
    if ($arm -eq 'A' -and !(Test-Path -LiteralPath (Join-Path $evidence 'v32-inference-1.json'))) {
        Invoke-Probe 'inference' @('-B','paper_repro/score_type_graph.py','v32')
    }
}
