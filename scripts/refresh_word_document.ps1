param(
    [Parameter(Mandatory=$true)][string]$DocPath,
    [switch]$ExportPdf
)
$ErrorActionPreference='Stop'
$resolved=(Resolve-Path -LiteralPath $DocPath).Path
$pdfPath=[System.IO.Path]::ChangeExtension($resolved,'.pdf')
$word=$null; $doc=$null
try {
    $word=New-Object -ComObject Word.Application
    $word.Visible=$false
    $word.DisplayAlerts=0
    $doc=$word.Documents.Open($resolved,$false,$false)
    $doc.TrackRevisions=$false
    try {
        for($i=1;$i -le $doc.TablesOfContents.Count;$i++){ $doc.TablesOfContents.Item($i).Update() }
    } catch {}
    try { $doc.Fields.Update() } catch {}
    $doc.Repaginate()
    $doc.Save()
    if($ExportPdf){
        if(Test-Path -LiteralPath $pdfPath){ Remove-Item -LiteralPath $pdfPath -Force }
        $doc.ExportAsFixedFormat($pdfPath,17)
    }
    "docx=$resolved"
    if($ExportPdf){"pdf=$pdfPath"}
    "pages=$($doc.ComputeStatistics(2))"
}
finally {
    if($doc){$doc.Close($false)}
    if($word){$word.Quit()}
}
