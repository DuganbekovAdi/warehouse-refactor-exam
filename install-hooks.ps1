$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot ".git")).Path
$sourceHook = Join-Path $PSScriptRoot "hooks\pre-commit"
$targetHook = Join-Path $repoRoot "hooks\pre-commit"

Copy-Item -Force $sourceHook $targetHook
Write-Host "Installed pre-commit hook at $targetHook"
