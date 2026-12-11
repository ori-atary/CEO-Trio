# Thin wrapper: runs install.py with the interpreter you name. All behaviour lives in install.py.
#   .\install.ps1 -Python C:\path\to\python.exe [-Replace] [-DryRun] [-Uninstall] [-ConfigDir <folder>] [-OldCheckout <old path>]
# Run it from the main checkout, which stays on main: the installed skills link to this checkout.
param(
    [Parameter(Mandatory = $true)][string]$Python,
    [switch]$Replace,
    [switch]$DryRun,
    [switch]$Uninstall,
    [string]$ConfigDir,
    [string]$OldCheckout
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) { Write-Error "Interpreter not found: $Python"; exit 1 }
$argv = @((Join-Path $PSScriptRoot 'install.py'))
if ($Replace) { $argv += '--replace' }
if ($DryRun) { $argv += '--dry-run' }
if ($Uninstall) { $argv += '--uninstall' }
if ($ConfigDir) { $argv += @('--config-dir', $ConfigDir) }
if ($OldCheckout) { $argv += @('--old-checkout', $OldCheckout) }
& $Python @argv
exit $LASTEXITCODE
