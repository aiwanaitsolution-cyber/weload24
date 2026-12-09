param(
  [string]$OutputDirectory = "./backups",
  [string]$Database = "weload24",
  [string]$User = "weload24",
  [string]$Host = "127.0.0.1"
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$target = Join-Path $OutputDirectory "$Database-$stamp.sql"
if (-not $env:WELOAD24_DB_PASSWORD) { throw "Set WELOAD24_DB_PASSWORD in the process environment before running backups." }
$env:MYSQL_PWD = $env:WELOAD24_DB_PASSWORD
& mysqldump --single-transaction --routines --events --triggers --host=$Host --user=$User --databases $Database | Out-File -Encoding utf8 $target
Remove-Item Env:MYSQL_PWD
Write-Output "Backup created: $target"
