
# =====================================================
# Project: Student and Course Management System
# Purpose: Prepare isolated SQL installation scripts
# =====================================================

[CmdletBinding()]
param()

Set-StrictMode -Version Latest

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot

$sourceDatabase = "scms_db"
$targetDatabase = "scms_transaction_test"

$outputDirectory = Join-Path `
    $projectRoot "sql\transactions\setup"

$sourceFiles = @(
    "sql\views\01_create_views.sql",
    "sql\procedures\01_student_procedures.sql",
    "sql\procedures\02_course_procedures.sql",
    "sql\procedures\03_dashboard_procedures.sql",
    "sql\procedures\04_validation_procedures.sql",
    "sql\procedures\05_transactional_procedures.sql"
)

$utf8 = [System.Text.UTF8Encoding]::new($false)

$preparedFiles = @()

Write-Host ""
Write-Host "SCMS - Transaction SQL Preparation" `
    -ForegroundColor Cyan

Write-Host "Source database: $sourceDatabase"
Write-Host "Target database: $targetDatabase"
Write-Host ""

# Validate all source files before writing output.

foreach ($relativePath in $sourceFiles) {

    $sourcePath = Join-Path $projectRoot $relativePath

    if (-not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) {
        throw "Required SQL source file missing: $relativePath"
    }

    $content = [System.IO.File]::ReadAllText($sourcePath)

    $pattern = '(?im)^\s*USE\s+scms_db\s*;'

    $matchesFound = [regex]::Matches($content, $pattern)

    if ($matchesFound.Count -ne 1) {
        throw "Expected exactly one database declaration in $relativePath"
    }

    $convertedContent = [regex]::Replace(
        $content,
        $pattern,
        "USE $targetDatabase;"
    )

    # Prevent remaining references to the main database.

    if ($convertedContent -match '(?i)\bscms_db\b') {
        throw "Main database reference remains in $relativePath"
    }

    $fileName = Split-Path $sourcePath -Leaf

    $preparedFiles += [PSCustomObject]@{
        Name = $fileName
        Content = $convertedContent
    }
}

New-Item `
    -ItemType Directory `
    -Path $outputDirectory `
    -Force | Out-Null

# Write validated SQL files.

foreach ($file in $preparedFiles) {

    $destination = Join-Path $outputDirectory $file.Name

    [System.IO.File]::WriteAllText(
        $destination,
        $file.Content,
        $utf8
    )

    Write-Host "[PASS] $($file.Name)" `
        -ForegroundColor Green
}

Write-Host ""
Write-Host "Preparation completed successfully." `
    -ForegroundColor Green

Write-Host "Generated files: $($preparedFiles.Count)"
Write-Host "Output directory: $outputDirectory"

Write-Host ""
Write-Host "No database connection was opened."
Write-Host "No SQL statements were executed."
Write-Host "Original SQL files were not modified."
