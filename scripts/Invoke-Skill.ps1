<#
.SYNOPSIS
PowerShell runner for standalone skill repository dat-exploratory-data-analysis-eda.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/dat-exploratory-data-analysis-eda'
)

$ErrorActionPreference = 'Stop'
$SkillId = '201'
$SkillSlug = 'dat-exploratory-data-analysis-eda'
$RepoUrl = 'https://github.com/vbc-official/dat-exploratory-data-analysis-eda.git'

$RequiredInputs = @(
    @{ Field = 'Dataset File or Query'; Detail = 'Path to CSV/Parquet/Excel file or SQL table reference with read access.' },
    @{ Field = 'Expected Entity Grain'; Detail = 'What one row represents (e.g., one order line, one user-day, one event).' },
    @{ Field = 'Business Question'; Detail = 'Primary decision or hypothesis the dataset is meant to inform.' },
    @{ Field = 'Key Columns List'; Detail = 'Identifier, timestamp, target metric, and primary segmentation columns.' }
)
$Checklist = @(
    'Schema and grain verification report with primary key uniqueness results.',
    'Per-column profiling summary (type, null %, distinct count, min/median/p99/max).',
    'Prioritized list of data anomalies, sentinel values, and cross-field rule violations.',
    'Recommended cleaning rules and safe filter conditions for downstream analysis.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Structured Exploratory Data Analysis (EDA) for Messy Datasets'
            Category = 'Data Analytics & Spreadsheets'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
