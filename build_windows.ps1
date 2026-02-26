param(
    [ValidateSet('onefile','onedir')]
    [string]$BuildType = 'onefile',
    [string]$IconPath = ''
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path '.venv')) {
    python -m venv .venv
}

.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install pyinstaller pytest

$baseArgs = @('--noconsole', '-n', 'txt2gift', 'txt2gift/__main__.py')
if ($BuildType -eq 'onefile') {
    $baseArgs = @('--onefile') + $baseArgs
}
if ($IconPath -ne '') {
    $baseArgs = $baseArgs + @('--icon', $IconPath)
}

if ($BuildType -eq 'onefile' -and (Test-Path 'dist\txt2gift.exe')) {
    $running = Get-Process -Name 'txt2gift' -ErrorAction SilentlyContinue
    if ($running) {
        throw "dist\\txt2gift.exe is in use. Close txt2gift.exe (or end the txt2gift process) and rerun the build."
    }
}

.\.venv\Scripts\pyinstaller @baseArgs
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE."
}

Write-Host "Build complete. See dist\\txt2gift.exe (onefile) or dist\\txt2gift\\ (onedir)."
