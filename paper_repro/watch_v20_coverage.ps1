$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $repo
$env:PYTHONIOENCODING = 'utf-8'
$dir = Join-Path $PSScriptRoot 'evidence/table3-v20-coverage'
$logs = Join-Path $PSScriptRoot 'runs'
$task = 'DHGCMDA C1 v20 coverage'
$cli = Join-Path $env:LOCALAPPDATA 'Programs/orca/resources/bin/orca.exe'
$python = (Resolve-Path '.venv/Scripts/python.exe').Path
$receiptPath = Join-Path $logs 'v20-coverage-watch.log'
function Send-Progress([string]$body) {
    $inventory = & $cli terminal list --json | ConvertFrom-Json
    $dest = @($inventory.result.terminals | Where-Object {
        $_.tabId -eq 'f60583aa-2104-4d0b-bba8-0820ba5d9da3' -and $_.agentIdentity -eq 'codex'
    })
    if ($dest.Count -ne 1) { throw 'No unique coordinating terminal' }
    $handle = $dest[0].handle
    $receipt = & $cli orchestration send --from $handle --to $handle --subject 'DHGCMDA v2.0 full coverage' --body $body --json | ConvertFrom-Json
    if (-not $receipt.ok) { throw 'Orca delivery failed' }
    Add-Content -LiteralPath $receiptPath -Value "$(Get-Date -Format o) $($receipt.result.messageId) $body"
}
$result = Join-Path $dir 'result.json'
if (-not (Test-Path -LiteralPath $result)) {
    $live = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
        $_.CommandLine -match 'run_v20_coverage\.py\s+run\b'
    })
    if ($live.Count -eq 0) {
        Send-Progress 'Coverage run stopped before completion. Check v20-coverage.err and resume from verified folds.'
        return
    }
    $folds = @(Get-ChildItem $dir -Filter 'fold*.json').Count
    $log = Join-Path $logs 'v20-coverage.log'
    $status = Get-Content -Encoding utf8 $log | Where-Object {
        $_ -match '^=== Cross Validation Fold|^Epoch [0-9]+,'
    } | Select-Object -Last 1
    Send-Progress "$folds/5 verified folds. Latest training log: $status"
    Wait-Process -Id $live.ProcessId -Timeout 1720 -ErrorAction SilentlyContinue
    if (Get-Process -Id $live.ProcessId -ErrorAction SilentlyContinue) { return }
}
if (-not (Test-Path -LiteralPath $result)) {
    Send-Progress 'Coverage run exited without result.json. Inspect the error log before interpreting partial scores.'
    return
}
& $python -B paper_repro/run_v20_coverage.py verify *> (Join-Path $logs 'v20-coverage-verify.log')
if ($LASTEXITCODE -ne 0) { Send-Progress 'Final verification failed. Inspect v20-coverage-verify.log.'; return }
$r = Get-Content -Raw -Encoding utf8 $result | ConvertFrom-Json
Send-Progress "Verified 5/5 folds, 1498 unique pairs. Mean P/R/F1 $($r.mean_prf -join ', '). Shared correct $($r.shared_hits)/1340, added correct $($r.added_hits)/158. Review table3-v20-coverage/README.md."
Disable-ScheduledTask -TaskName $task | Out-Null
