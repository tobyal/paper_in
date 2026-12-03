param([switch]$Initialize, [switch]$InventoryOnly)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
$OutputEncoding = [Console]::OutputEncoding
$paperRoot = [IO.Path]::GetFullPath($PSScriptRoot)
$projectRoot = Split-Path -Parent $paperRoot
$config = Get-Content -LiteralPath (Join-Path $paperRoot 'sync.config.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$sshTarget = $config.ssh_host
$sshOptions = @('-o','BatchMode=yes','-o','ClearAllForwardings=yes','-o','ConnectTimeout=15')
$jobRoot = Join-Path ([IO.Path]::GetTempPath()) ('paper-sync-' + [Guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($jobRoot) | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Write-Utf8($Path, $Value) { [IO.File]::WriteAllText($Path, $Value, $utf8) }
function File-Hash($Path) {
    $algorithm = [Security.Cryptography.SHA256]::Create()
    $stream = [IO.File]::OpenRead($Path)
    try { return [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace('-','').ToLowerInvariant() }
    finally { $stream.Dispose(); $algorithm.Dispose() }
}
function Invoke-Native($Program, $Arguments) {
    $result = & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed (exit $LASTEXITCODE): $($result -join "`n")" }
    return ($result -join "`n")
}
function Assert-Regular($Item) {
    if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw "Symbolic link/junction refused: $($Item.FullName)" }
}
function Relative-Path($Path) {
    $full = [IO.Path]::GetFullPath($Path)
    if (!$full.StartsWith($projectRoot + [IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) { throw "Path escapes project: $full" }
    $relative = $full.Substring($projectRoot.Length+1).Replace('\','/')
    if ($relative -match '[\x00-\x1f\x7f:]|(^|/)\.git(/|$)') { throw "Unsafe path: $relative" }
    return $relative
}
try {
    $ancestor = Get-Item -LiteralPath $paperRoot -Force
    while ($null -ne $ancestor) { Assert-Regular $ancestor; $ancestor = $ancestor.Parent }
    $files = New-Object 'System.Collections.Generic.List[object]'
    $skippedFigureFiles = 0
    $directories = New-Object 'System.Collections.Generic.List[string]'
    $directories.Add('paper')
    $queue = New-Object 'System.Collections.Generic.Queue[string]'
    $queue.Enqueue($paperRoot)
    while ($queue.Count -gt 0) {
        foreach ($item in Get-ChildItem -LiteralPath $queue.Dequeue() -Force) {
            Assert-Regular $item
            $rel = Relative-Path $item.FullName
            if ($item.PSIsContainer) { $directories.Add($rel); $queue.Enqueue($item.FullName); continue }
            if (($rel.Split('/') -contains 'figures') -and $item.Extension.ToLowerInvariant() -ne '.png') {
                $skippedFigureFiles++
                continue
            }
            $files.Add(@{path=$rel;sha256=(File-Hash $item.FullName);size=$item.Length})
        }
    }
    if ($Initialize) {
        $prompt = Get-Item -LiteralPath (Join-Path $projectRoot 'prompt.md') -Force
        Assert-Regular $prompt
        $files.Add(@{path='prompt.md';sha256=(File-Hash $prompt.FullName);size=$prompt.Length})
    }
    $manifest = @{config=$config;initialize=[bool]$Initialize;skipped_figures=$skippedFigureFiles;files=@($files.ToArray() | Sort-Object path);directories=@($directories.ToArray() | Sort-Object)}
    $manifestPath = Join-Path $jobRoot 'manifest.json'
    Write-Utf8 $manifestPath ($manifest | ConvertTo-Json -Depth 8)
    Write-Host "Skipped non-PNG files under figures: $skippedFigureFiles"
    if ($InventoryOnly) { Write-Host "Inventory passed: $($files.Count) files; $manifestPath"; exit 0 }
    if ($sshTarget -notmatch '^[a-zA-Z0-9_.-]+$') { throw 'Invalid SSH alias in sync.config.json' }
    Write-Host "Checking $sshTarget and isolated main publication workspace..."
    $remoteJob = Invoke-Native 'ssh' ($sshOptions + @($sshTarget,'mktemp -d /tmp/paper-sync-XXXXXXXX'))
    $remoteJob = $remoteJob.Trim()
    if ($remoteJob -notmatch '^/tmp/paper-sync-[a-zA-Z0-9]+$') { throw "Unexpected remote temporary path: $remoteJob" }
    $helper = Join-Path $paperRoot 'sync_paper_server.py'
    Invoke-Native 'scp' (@('-q') + $sshOptions + @($helper,$manifestPath,"${sshTarget}:${remoteJob}/")) | Out-Null
    $answer = Invoke-Native 'ssh' ($sshOptions + @($sshTarget,"python3 $remoteJob/sync_paper_server.py prepare $remoteJob/manifest.json"))
    Write-Utf8 (Join-Path $jobRoot 'prepare.json') $answer
    $plan = $answer | ConvertFrom-Json
    if (!$plan.ok) { throw $plan.error }
    Write-Host "Upload: $(@($plan.need).Count) new/changed files; retained server files are not deleted."
    $payload = Join-Path $jobRoot 'payload.zip'
    Add-Type -AssemblyName System.IO.Compression
    $stream = [IO.File]::Open($payload,[IO.FileMode]::CreateNew)
    $zip = New-Object IO.Compression.ZipArchive($stream,[IO.Compression.ZipArchiveMode]::Create,$false)
    try {
        foreach ($rel in @($plan.need)) {
            $source = Join-Path $projectRoot $rel.Replace('/','\')
            $item = Get-Item -LiteralPath $source -Force; Assert-Regular $item
            $entry = $zip.CreateEntry($rel,[IO.Compression.CompressionLevel]::Fastest)
            $inputStream = [IO.File]::OpenRead($source); $outputStream = $entry.Open()
            try { $inputStream.CopyTo($outputStream) } finally { $inputStream.Dispose(); $outputStream.Dispose() }
        }
    } finally { $zip.Dispose(); $stream.Dispose() }
    Invoke-Native 'scp' (@('-q') + $sshOptions + @($payload,"${sshTarget}:${remoteJob}/payload.zip")) | Out-Null
    $answer = Invoke-Native 'ssh' ($sshOptions + @($sshTarget,"python3 $remoteJob/sync_paper_server.py apply $remoteJob/manifest.json"))
    Write-Utf8 (Join-Path $jobRoot 'result.json') $answer
    $result = $answer | ConvertFrom-Json
    if (!$result.ok) { throw $result.error }
    Write-Host "SUCCESS: $($result.message)"
    Write-Host "Main: $($result.head)"
    Write-Host "Server: $($result.worktree)"
    # Remove only this exact temporary upload, retaining small audit records.
    Remove-Item -LiteralPath $payload
    Write-Host "Local records: $jobRoot"
    exit 0
} catch {
    Write-Utf8 (Join-Path $jobRoot 'error.txt') ($_ | Out-String)
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Stopped. Records: $jobRoot"
    Write-Host 'If push failed after a commit, rerun this entry after connectivity/permissions recover. Do not reset or force-push.'
    exit 1
}
