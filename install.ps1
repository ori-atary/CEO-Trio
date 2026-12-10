# Links this checkout's skills into ~/.claude/skills, so every project on the machine runs the repo's version.
# Run from the main checkout, which stays on main: a branch checked out here would change every project at once.
$ErrorActionPreference = 'Stop'
$repo = $PSScriptRoot
$skills = Join-Path $HOME '.claude\skills'
$backup = Join-Path $HOME ('.claude\ceo-trio\backup-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
foreach ($name in 'trio', 'compaction-roleopt') {
    $target = Join-Path $repo "skills\$name"
    $link = Join-Path $skills $name
    if (Test-Path $link) {
        $item = Get-Item $link -Force
        if ($item.LinkType -eq 'Junction' -and $item.Target -contains $target) { Write-Output "$name already linked"; continue }
        New-Item -ItemType Directory -Force $backup | Out-Null
        Move-Item $link (Join-Path $backup $name)
        Write-Output "$name backed up to $backup"
    }
    New-Item -ItemType Junction -Path $link -Target $target | Out-Null
    Write-Output "$name -> $target"
}
