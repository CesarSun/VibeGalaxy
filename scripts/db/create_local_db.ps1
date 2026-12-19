# Creates the local VibeGalaxy database once. Run from the project folder:
#   powershell -ExecutionPolicy Bypass -File scripts\db\create_local_db.ps1
# psql will ask for the password of your existing "postgres" user (it is not stored anywhere).
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$envFile = Join-Path $root ".env"
$psql = "S:\PostgreSQL\17\bin\psql.exe"
if (-not (Test-Path $psql)) { throw "psql not found at $psql" }

$password = $null
if (Test-Path $envFile) {
    $line = Get-Content $envFile | Where-Object { $_ -match '^VG_DB_PASSWORD=(.+)$' } | Select-Object -First 1
    if ($line) { $password = $line.Substring("VG_DB_PASSWORD=".Length) }
}
if (-not $password) {
    $bytes = New-Object byte[] 24
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $password = ([Convert]::ToBase64String($bytes)) -replace '[+/=]', 'x'
    $lines = @(
        "DJANGO_ENV=dev",
        "VG_DB_NAME=vibegalaxy_dev",
        "VG_DB_USER=vibegalaxy",
        "VG_DB_PASSWORD=$password",
        "VG_DB_HOST=localhost",
        "VG_DB_PORT=5432"
    )
    Add-Content -Path $envFile -Value $lines -Encoding utf8
    Write-Host "Created .env with a new random password for the vibegalaxy user."
}

& $psql -h localhost -p 5432 -U postgres -d postgres -v "pw=$password" -f (Join-Path $PSScriptRoot "create_local_db.sql")
if ($LASTEXITCODE -ne 0) { throw "psql failed with exit code $LASTEXITCODE" }
