param(
    [string]$DbName = "perf_test",
    [string]$DbUser = "postgres",
    [string]$DbPass = "postgres",
    [string]$DbHost = "localhost",
    [string]$DbPort = "5432"
)

$Env:PGPASSWORD = $DbPass

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$DataDir = Join-Path -Path $ProjectRoot -ChildPath "data"

Write-Host "=== Step 1: Generating 5,000,000 records ==="
python (Join-Path -Path $ProjectRoot -ChildPath "generate_data.py")
if (-not $?) { Write-Host "Data generation failed!" -ForegroundColor Red; exit 1 }

Write-Host "`n=== Step 2: Creating tables ==="
& psql -h $DbHost -p $DbPort -U $DbUser -d $DbName -f (Join-Path -Path $ProjectRoot -ChildPath "setup.sql")
if (-not $?) { Write-Host "Table creation failed!" -ForegroundColor Red; exit 1 }

Write-Host "`n=== Step 3: Loading data into users_noindex ==="
$csvFiles = Get-ChildItem -Path $DataDir -Filter "part_*.csv" | Sort-Object Name
foreach ($file in $csvFiles) {
    Write-Host "Loading $($file.Name) into users_noindex ..."
    $copyCmd = "\copy users_noindex(name, email, age, city) FROM '$($file.FullName)' WITH CSV HEADER;"
    & psql -h $DbHost -p $DbPort -U $DbUser -d $DbName -c $copyCmd
    if (-not $?) { Write-Host "Loading $($file.Name) failed!" -ForegroundColor Red; exit 1 }
}

Write-Host "`n=== Step 4: Loading data into users_indexed ==="
foreach ($file in $csvFiles) {
    Write-Host "Loading $($file.Name) into users_indexed ..."
    $copyCmd = "\copy users_indexed(name, email, age, city) FROM '$($file.FullName)' WITH CSV HEADER;"
    & psql -h $DbHost -p $DbPort -U $DbUser -d $DbName -c $copyCmd
    if (-not $?) { Write-Host "Loading $($file.Name) failed!" -ForegroundColor Red; exit 1 }
}

Write-Host "`n=== Step 5: Verifying row counts ==="
& psql -h $DbHost -p $DbPort -U $DbUser -d $DbName -c "SELECT 'users_noindex' AS table_name, COUNT(*) AS total FROM users_noindex UNION ALL SELECT 'users_indexed', COUNT(*) FROM users_indexed;"
if (-not $?) { Write-Host "Verification failed!" -ForegroundColor Red; exit 1 }

Write-Host "`n=== All done! ==="
Write-Host "Run the dashboard: cd '$ProjectRoot' && streamlit run dashboard.py"
