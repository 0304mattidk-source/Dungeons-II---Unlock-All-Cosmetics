param(
    [string]$Configuration = "Release"
)

$ErrorActionPreference = "Stop"

$repoRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
$project = Join-Path $repoRoot "RuntimeMod\UnlockAllCosmetics.csproj"
$packageDirectory = Join-Path $repoRoot "RuntimeMod\bin\NeoRune\Pak"
$releaseDirectory = Join-Path $repoRoot "Release"
$stagingDirectory = Join-Path ([System.IO.Path]::GetTempPath()) "UnlockAllCosmetics-Release"
$modFolder = Join-Path $stagingDirectory "UnlockAllCosmetics"
$zipPath = Join-Path $releaseDirectory "UnlockAllCosmetics.zip"

if (-not (Get-Command dotnet -ErrorAction SilentlyContinue)) {
    throw ".NET 10 SDK was not found. Install the .NET 10 SDK before building this mod."
}

$sdks = & dotnet --list-sdks
if ($LASTEXITCODE -ne 0 -or -not ($sdks | Where-Object { $_ -match "^10\." })) {
    throw ".NET 10 SDK is required. Install it from https://dotnet.microsoft.com/download"
}

if (-not (Test-Path -LiteralPath $project -PathType Leaf)) {
    throw "Mod project not found: $project"
}

Write-Host "Building Unlock All Cosmetics with NeoRune (developer-side toolchain)..."
& dotnet build $project --configuration $Configuration -p:NeoRuneInstall=false
if ($LASTEXITCODE -ne 0) {
    throw "NeoRune build failed with exit code $LASTEXITCODE."
}

$requiredFiles = @(
    "UnlockAllCosmetics_P.pak",
    "UnlockAllCosmetics_P.utoc",
    "UnlockAllCosmetics_P.ucas"
)

foreach ($file in $requiredFiles) {
    $path = Join-Path $packageDirectory $file
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Expected package file was not created: $path"
    }
}

if (Test-Path -LiteralPath $stagingDirectory) {
    Remove-Item -LiteralPath $stagingDirectory -Recurse -Force
}
New-Item -ItemType Directory -Path $modFolder -Force | Out-Null
New-Item -ItemType Directory -Path $releaseDirectory -Force | Out-Null

foreach ($file in $requiredFiles) {
    Copy-Item -LiteralPath (Join-Path $packageDirectory $file) -Destination $modFolder -Force
}

if (Test-Path -LiteralPath $zipPath) {
    Remove-Item -LiteralPath $zipPath -Force
}
Compress-Archive -Path $modFolder -DestinationPath $zipPath -CompressionLevel Optimal

Write-Host ""
Write-Host "Package created: $zipPath"
Write-Host "Players only need Minecraft Dungeons II and Blueprint Loader."
