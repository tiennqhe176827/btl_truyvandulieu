param([Parameter(Mandatory=$true)][string]$InputPath,[Parameter(Mandatory=$true)][string]$OutputPath)
$ErrorActionPreference='Stop'
$TaskPowerPoint=$null; $TaskPresentation=$null
try {
    $TaskPowerPoint=New-Object -ComObject PowerPoint.Application
    $TaskPresentation=$TaskPowerPoint.Presentations.Open((Resolve-Path -LiteralPath $InputPath).Path,$true,$false,$false)
    $TaskPresentation.SaveAs([IO.Path]::GetFullPath($OutputPath),32)
} finally {
    if ($null -ne $TaskPresentation) { $TaskPresentation.Close(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($TaskPresentation) }
    if ($null -ne $TaskPowerPoint) { $TaskPowerPoint.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($TaskPowerPoint) }
}
