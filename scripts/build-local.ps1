param(
    [string]$ModKitPath = (Join-Path (Split-Path -Parent $PSScriptRoot) ".tooling\Dungeons-II-Mod-Kit")
)

$ErrorActionPreference = "Stop"

function Stop-Build([string]$Message) {
    Write-Error $Message
    exit 1
}

$repoRoot = Split-Path -Parent $PSScriptRoot
$repoRoot = [System.IO.Path]::GetFullPath($repoRoot)
$kitRoot = [System.IO.Path]::GetFullPath($ModKitPath)

if (-not (Test-Path -LiteralPath $kitRoot -PathType Container)) {
    Stop-Build @"
Mod Kit folder not found:
  $kitRoot

Clone the upstream Mod Kit first:
  git clone https://github.com/Dokucraft/Dungeons-II-Mod-Kit.git "$kitRoot"

Then review its terms and configure Settings/game_directory.txt and
Settings/editor_directory.txt inside that local Mod Kit copy.
"@
}

$required = @(
    "cook_assets.bat",
    "package_for_release.bat",
    "UE5Project\Dungeons.uproject",
    "Internal\mod_id.bat",
    "Settings\mod_info.json"
)
foreach ($relativePath in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $kitRoot $relativePath) -PathType Leaf)) {
        Stop-Build "The supplied folder does not look like the Dungeons II Mod Kit. Missing: $relativePath"
    }
}

$gitRemote = (& git -C $kitRoot remote get-url origin 2>$null)
if ($LASTEXITCODE -ne 0 -or ($gitRemote -notmatch "github\.com[:/]Dokucraft/Dungeons-II-Mod-Kit(?:\.git)?$")) {
    Stop-Build "For safety, ModKitPath must be a Git clone of https://github.com/Dokucraft/Dungeons-II-Mod-Kit."
}


$expectedKitCommit = "c6bf6487f47130b81757086e14ac614627605e40"
$actualKitCommit = (& git -C $kitRoot rev-parse HEAD 2>$null).Trim()
if ($LASTEXITCODE -ne 0 -or $actualKitCommit -ne $expectedKitCommit) {
    Stop-Build "Unsupported Mod Kit revision. Check out the tested commit $expectedKitCommit as described in README.md."
}

$metadataPath = Join-Path $repoRoot "Settings\mod_info.json"
try {
    $metadata = Get-Content -LiteralPath $metadataPath -Raw | ConvertFrom-Json
} catch {
    Stop-Build "Could not read Settings/mod_info.json: $($_.Exception.Message)"
}
if (-not $metadata.id) {
    Stop-Build 'Settings/mod_info.json must contain a non-empty "id".'
}

# Automatically inventory the installed game's cosmetic assets before packaging.
$scannerPath = Join-Path $repoRoot "scripts\scan_game_cosmetics.py"
$auditPath = Join-Path $repoRoot "cosmetic-audit.json"
Write-Host "Scanning the installed game's Asset Registry for cosmetics..."
& python $scannerPath --mod-kit-path $kitRoot --output $auditPath
if ($LASTEXITCODE -ne 0) {
    Stop-Build "The automatic cosmetic asset scan failed. Check the Mod Kit and game directory settings."
}

# Require real mod source before running the Unreal cooker. This avoids publishing an empty/no-op package.
$sourceMap = [ordered]@{
    "Dungeons" = "Dungeons"
    "Textures" = "Textures"
    "Precooked" = "Precooked"
}
$sourceFileCount = 0
foreach ($sourceName in $sourceMap.Keys) {
    $sourcePath = Join-Path $repoRoot "ModSource\$sourceName"
    if (Test-Path -LiteralPath $sourcePath -PathType Container) {
        $sourceFileCount += @(
            Get-ChildItem -LiteralPath $sourcePath -File -Recurse |
            Where-Object { $_.Name -notin @(".gitkeep", "README.md") }
        ).Count
    }
}
if ($sourceFileCount -eq 0) {
    Stop-Build "No mod assets found. Add supported source files under ModSource\Dungeons, ModSource\Textures, or ModSource\Precooked first."
}

$kitSettings = Join-Path $kitRoot "Settings"
Copy-Item -LiteralPath $metadataPath -Destination (Join-Path $kitSettings "mod_info.json") -Force

foreach ($sourceName in $sourceMap.Keys) {
    $sourcePath = Join-Path $repoRoot "ModSource\$sourceName"
    $destinationPath = Join-Path $kitRoot $sourceMap[$sourceName]
    if (-not (Test-Path -LiteralPath $sourcePath -PathType Container)) {
        New-Item -ItemType Directory -Path $sourcePath -Force | Out-Null
    }
    # The selected Mod Kit copy is dedicated to this mod; mirror prevents deleted source files lingering in a package.
    & robocopy $sourcePath $destinationPath /MIR /R:2 /W:2 /XF .gitkeep README.md /NFL /NDL /NJH /NJS /NC /NS
    if ($LASTEXITCODE -ge 8) {
        Stop-Build "Could not synchronize ModSource\$sourceName to the Mod Kit (robocopy exit code $LASTEXITCODE)."
    }
}

Push-Location $kitRoot
try {
    Write-Host "Cooking Unreal assets with the Dungeons II Mod Kit..."
    & cmd.exe /c "cook_assets.bat"
    if ($LASTEXITCODE -ne 0) {
        Stop-Build "The Mod Kit's cook_assets.bat failed with exit code $LASTEXITCODE."
    }

    Write-Host "Packaging the mod release..."
    & cmd.exe /c "package_for_release.bat"
    if ($LASTEXITCODE -ne 0) {
        Stop-Build "The Mod Kit's package_for_release.bat failed with exit code $LASTEXITCODE."
    }

    $releasePath = Join-Path $kitRoot ("Release\{0}.zip" -f $metadata.id)
    if (-not (Test-Path -LiteralPath $releasePath -PathType Leaf)) {
        Stop-Build "The build command finished, but the expected release ZIP was not found: $releasePath"
    }

    $repoRelease = Join-Path $repoRoot "Release"
    New-Item -ItemType Directory -Path $repoRelease -Force | Out-Null
    $finalPath = Join-Path $repoRelease ([System.IO.Path]::GetFileName($releasePath))
    Copy-Item -LiteralPath $releasePath -Destination $finalPath -Force
    Write-Host "Build complete: $finalPath"
} finally {
    Pop-Location
}
