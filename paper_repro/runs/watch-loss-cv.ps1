$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Resolve-Path (Join-Path $PSScriptRoot '../..'))
$env:PYTHONUTF8='1'
$env:PYTHONIOENCODING='utf-8'
$python=(Resolve-Path '.venv/Scripts/python.exe').Path
$folder='paper_repro/evidence/table3-v32/loss-cv'
$task='DHGCMDA loss CV progress'
$cli="$env:LOCALAPPDATA\Programs\orca\resources\bin\orca.exe"
$done=$false
try {
    $arms=@('release','logits')
    if ((Test-Path "$folder/release/completion.json") -and (Test-Path "$folder/logits/completion.json")) {
        $extra = & $python -B paper_repro/finish_loss_cv.py --needs-matched | Select-Object -Last 1
        if ($LASTEXITCODE -ne 0 -or $extra -notin @('yes','no')) {throw 'Could not verify initialization'}
        if ($extra -eq 'yes') {$arms += 'matched'}
    }
    $lines=@()
    $pending=$false
    foreach ($arm in $arms) {
        $log=Join-Path $PSScriptRoot "loss-cv-$arm.log"
        if (Test-Path "$folder/$arm/completion.json") {
            $count=(Get-Content -Raw "$folder/$arm/completion.json"|ConvertFrom-Json).folds
            $lines+="$arm completed $count folds"
        } else {
            $pending=$true
            $live=Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {$_.CommandLine -match "run_loss_cv\.py\s+$arm\b"}
            if (-not $live) {
                if (Test-Path $log) {throw "$arm stopped unexpectedly. Inspect loss-cv-$arm.err and resume from the last verified fold."}
                Start-Process $python -WindowStyle Hidden -ArgumentList @('-u','-B','paper_repro/run_loss_cv.py',$arm) -WorkingDirectory (Get-Location).Path -RedirectStandardOutput $log -RedirectStandardError (Join-Path $PSScriptRoot "loss-cv-$arm.err")
            }
            if (Test-Path $log) {
                $foldLine=(Select-String -Path $log -Pattern '^Starting .+ fold' | Select-Object -Last 1).Line
                $epoch=(Select-String -Path $log -Pattern '^Epoch [0-9]+,' | Select-Object -Last 1).Line -replace ',.*',''
                $lines+="$foldLine $epoch"
            }
        }
    }
    $rows=@(Get-ChildItem "$folder/logits/fold*.json" -ErrorAction SilentlyContinue)
    $sum=0.0
    foreach ($row in $rows) {$sum+=(Get-Content $row.FullName -Raw | ConvertFrom-Json).metrics.top1_recall}
    $lines+="sequential folds saved $($rows.Count); recall upper $([Math]::Round(($sum+5-$rows.Count)/5,6)); baseline pilot fold 1 recall 0.445816"
    if (-not $pending) {
        foreach ($arm in $arms) {
            & $python -B paper_repro/run_loss_cv.py $arm --verify *> (Join-Path $PSScriptRoot "loss-cv-$arm-verify.log")
            if ($LASTEXITCODE -ne 0) {throw "Verification failed: $arm"}
        }
        & $python -B paper_repro/finish_loss_cv.py *> (Join-Path $PSScriptRoot 'loss-cv-finalize.log')
        if ($LASTEXITCODE -ne 0) {throw 'Final comparison failed. Inspect loss-cv-finalize.log'}
        $files = @(Get-ChildItem -Recurse -File $folder | Where-Object {$_.Extension -in '.json','.npz','.md'} | ForEach-Object {$_.FullName})
        git add -- $files | Out-Null
        if ($LASTEXITCODE -ne 0) {throw 'Could not stage verified results'}
        git diff --cached --quiet -- $files
        if ($LASTEXITCODE -eq 1) {
            git commit --only -m 'Archive verified sequential CV, matched fold and loss audit' -- $files | Out-Null
            if ($LASTEXITCODE -ne 0) {throw 'Could not commit verified results'}
        }
        $lines+='Verified paired IDs and scores; final report saved to loss-cv/README.md. Read and report findings.'
        $done=$true
    }
    $message=$lines -join '. '
} catch {$message="Loss CV requires attention. $($_.Exception.Message)"}
$inventory=& $cli terminal list --json | ConvertFrom-Json
$targets=@($inventory.result.terminals | Where-Object {$_.tabId -eq 'f60583aa-2104-4d0b-bba8-0820ba5d9da3' -and $_.agentIdentity -eq 'codex'})
if ($targets.Count -ne 1) {throw 'Coordinating tab has no unique live Codex terminal'}
$tab=$targets[0].handle
$receipt=& $cli orchestration send --from $tab --to $tab --subject 'DHGCMDA CV loss fold 2' --body $message --json | ConvertFrom-Json
if (-not $receipt.ok) {throw 'No delivery receipt'}
Add-Content (Join-Path $PSScriptRoot 'loss-cv-watch.log') "$(Get-Date -Format o) $($receipt.result.messageId) $message"
if ($done) {Disable-ScheduledTask -TaskName $task | Out-Null}
