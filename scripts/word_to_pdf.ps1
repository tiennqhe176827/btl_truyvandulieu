param([Parameter(Mandatory=$true)][string]$InputPath,[Parameter(Mandatory=$true)][string]$OutputPath)
$ErrorActionPreference='Stop'
$TaskWord=$null; $TaskDocument=$null
try {
    $TaskWord=New-Object -ComObject Word.Application
    $TaskWord.Visible=$false; $TaskWord.DisplayAlerts=0
    $TaskDocument=$TaskWord.Documents.Open((Resolve-Path -LiteralPath $InputPath).Path,$false,$true)
    $TaskDocument.Repaginate()
    $TaskDocument.ExportAsFixedFormat([IO.Path]::GetFullPath($OutputPath),17)
} finally {
    if ($null -ne $TaskDocument) { $TaskDocument.Close(0); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($TaskDocument) }
    if ($null -ne $TaskWord) { $TaskWord.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($TaskWord) }
}
