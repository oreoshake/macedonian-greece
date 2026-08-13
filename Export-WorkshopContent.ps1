<#
    Export-WorkshopContent.ps1

    Copies ONLY the files that make up the Civ VII mod (the payload that gets
    uploaded to the Steam Workshop) into a fixed folder on your Desktop
    (Desktop\macedonian-greece-workshop). Repeat runs overwrite that same
    folder and delete anything in it that is no longer part of the mod, so the
    Workshop upload path never changes. Skips repo/build scaffolding: .git,
    .claude, tools\, *.md (AGENTS/README), workshop_item.vdf,
    .gitignore/.gitattributes, and this script itself.

    Kept: macedonian-greece.modinfo, config\, data\, text\, and the mod's
    generated .png art (unit icons, civ symbol, panel background).

    The mod payload currently lives in the macedonian-greece\ subfolder of this
    repo. If it is ever flattened so the .modinfo sits at the repo root, this
    script finds it there instead - no edit needed.

    Usage (from anywhere):
        powershell -ExecutionPolicy Bypass -File .\Export-WorkshopContent.ps1

    The mod files live on the feat/macedonian-greece-civ branch, so run this
    from the worktree until that branch is merged:
        powershell -ExecutionPolicy Bypass -File .\Export-WorkshopContent.ps1 -Source ..\macedonian-greece-worktree

    If Windows blocks the script, right-click > Properties > Unblock, or run
    the command above (the -ExecutionPolicy Bypass handles it).
#>

[CmdletBinding()]
param(
    # Source = the repo. Defaults to the folder this script lives in (resolved
    # below - a loaded PowerShell profile can leave a stale global $PSScriptRoot
    # behind, so we don't trust it as a param default).
    [string]$Source,

    # Where to drop the clean copy. Defaults to your Desktop.
    [string]$DestRoot = [Environment]::GetFolderPath('Desktop'),

    # Folder name under $DestRoot. Fixed so the upload path never changes.
    [string]$DestName = 'macedonian-greece-workshop',

    # Skip opening the result in Explorer (handy for scripted/CI runs).
    [switch]$NoOpen
)

$ErrorActionPreference = 'Stop'

# The mod id, which is also the .modinfo basename and the payload folder name.
$ModName = 'macedonian-greece'
$ModInfo = "$ModName.modinfo"

if (-not $Source) { $Source = Split-Path -Parent $MyInvocation.MyCommand.Path }
if (-not $Source) { $Source = (Get-Location).Path }
$Source = (Resolve-Path $Source).Path

# The payload is either in the macedonian-greece\ subfolder (current layout) or
# at the repo root (if it is ever flattened). Prefer the subfolder.
$ModRoot = $null
foreach ($candidate in @((Join-Path $Source $ModName), $Source)) {
    if (Test-Path -LiteralPath (Join-Path $candidate $ModInfo)) { $ModRoot = $candidate; break }
}

# The export mirrors $Dest (see /PURGE below), so copying from the wrong folder
# would wipe a good export. Refuse to run unless we really found the mod.
if (-not $ModRoot) {
    Write-Error "Couldn't find $ModInfo under $Source (looked in .\$ModName\ and the root). Pass -Source <repo path>."
    exit 1
}

# Always the same folder, so Steam's upload path stays put between runs.
$Dest = Join-Path $DestRoot $DestName

Write-Host "Source: $ModRoot"
Write-Host "Dest:   $Dest"
Write-Host ""

# --- What to leave out -------------------------------------------------------
# Directories excluded anywhere in the tree (robocopy /XD).
# tools\ holds the icon generator, which is dev scaffolding rather than content.
$excludeDirs = @('.git', '.claude', 'tools')

# Files excluded by name/pattern anywhere in the tree (robocopy /XF).
$excludeFiles = @(
    '*.md'                      # AGENTS.md, README.md
    'workshop_item.vdf'         # steamcmd build script, not mod content
    '.gitignore'
    '.gitattributes'
    '*.ps1'                     # this script (in case it lives in the repo)
)

# Reusing one folder means stale files can linger, so mirror instead of merge.
# Only ever purge a folder we recognise as a previous export (or a brand new
# one) - never blow away something the user happens to have pointed us at.
$purge = $true
if (Test-Path -LiteralPath $Dest) {
    $looksLikeExport = Test-Path -LiteralPath (Join-Path $Dest $ModInfo)
    if (-not $looksLikeExport) {
        if (@(Get-ChildItem -Force -LiteralPath $Dest).Count -gt 0) {
            Write-Error "$Dest already exists and doesn't look like a previous export (no $ModInfo). Move or rename it, or pass -DestName."
            exit 1
        }
        $purge = $false   # empty folder: nothing to clean up
    }
}

# robocopy: /E copy subdirs incl. empty, /PURGE drop files gone from the source,
# /NFL /NDL quiet file/dir lists, /NJH no job header, /NP no per-file percentage.
$roboArgs = @($ModRoot, $Dest, '/E', '/NFL', '/NDL', '/NJH', '/NP')
if ($purge) { $roboArgs += '/PURGE' }
$roboArgs += '/XD'; $roboArgs += $excludeDirs
$roboArgs += '/XF'; $roboArgs += $excludeFiles

& robocopy @roboArgs | Out-Null

# robocopy exit codes 0-7 are success (8+ = error). Don't let 1/2/3 look like a failure.
if ($LASTEXITCODE -ge 8) {
    Write-Error "robocopy failed with exit code $LASTEXITCODE"
    exit $LASTEXITCODE
}

# The upload must have the .modinfo at its root or Civ VII won't see the mod.
if (-not (Test-Path -LiteralPath (Join-Path $Dest $ModInfo))) {
    Write-Error "Export finished but $Dest\$ModInfo is missing - the upload would not load."
    exit 1
}

Write-Host "Done. Clean upload folder:"
Write-Host "  $Dest"
Write-Host ""
Write-Host "Contents:"
Get-ChildItem -Recurse -File $Dest |
    ForEach-Object { "  " + $_.FullName.Substring($Dest.Length + 1) } |
    Sort-Object

# Open it in Explorer.
if (-not $NoOpen) { Start-Process explorer.exe $Dest }
