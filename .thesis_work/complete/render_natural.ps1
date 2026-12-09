$ErrorActionPreference = 'Stop'
$docxPath = 'D:\Final year\FYP\docs\Smart_Crop_Forecasting_Thesis_Natural_Language.docx'
$pdfPath = 'D:\Final year\FYP\docs\Smart_Crop_Forecasting_Thesis_Natural_Language.pdf'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($docxPath, $false, $false)
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    $doc.Fields.Update() | Out-Null
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    $doc.Save()
    $doc.ExportAsFixedFormat($pdfPath, 17)
    Write-Output "pages=$($doc.ComputeStatistics(2)) words=$($doc.ComputeStatistics(0))"
    $doc.Close($false)
} finally {
    try { $word.Quit() } catch { Write-Output 'The background Word application was already closed.' }
    try { [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null } catch {}
}
