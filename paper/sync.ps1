param([switch]$Initialize, [switch]$InventoryOnly)
& (Join-Path $PSScriptRoot "sync_paper.ps1") @PSBoundParameters
exit $LASTEXITCODE
