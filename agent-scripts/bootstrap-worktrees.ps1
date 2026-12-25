# PowerShell entry point for bootstrap-worktrees.sh. Runs it with the bash that ships with Git for Windows,
# because a plain "bash" on Windows can be WSL, which does not see the same Git setup.
$gitRoot = (git --exec-path) -replace '[\\/](mingw64|mingw32|clangarm64)[\\/].*$', ''
$bash = Join-Path $gitRoot 'bin\bash.exe'
if (-not (Test-Path $bash)) { $bash = 'bash' }
& $bash ("$PSScriptRoot/bootstrap-worktrees.sh" -replace '\\', '/') @args
exit $LASTEXITCODE
