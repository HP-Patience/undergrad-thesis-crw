param(
    [string]$DocPath = 'outputs/final/论文初稿_模板就地填充_基于LoRA微调的大语言模型中文金融情感分类研究.docx'
)
$ErrorActionPreference = 'Stop'
$docPath = (Resolve-Path -LiteralPath $DocPath).Path
$pdfPath = [System.IO.Path]::ChangeExtension($docPath, '.pdf')
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($docPath, $false, $false)
    $doc.TrackRevisions = $false

    $normalStyle = $null
    foreach ($s in $doc.Styles) {
        if ($s.NameLocal -eq 'Normal' -or $s.NameLocal -eq '正文') { $normalStyle = $s; break }
    }
    if ($normalStyle) {
        $normalStyle.Font.NameFarEast = '宋体'
        $normalStyle.Font.NameAscii = 'Times New Roman'
        $normalStyle.Font.NameOther = 'Times New Roman'
        $normalStyle.Font.Size = 10.5
        $normalStyle.ParagraphFormat.LineSpacingRule = 5
        $normalStyle.ParagraphFormat.LineSpacing = 15
    }

    $bodyCount = 0
    foreach ($p in $doc.Paragraphs) {
        $text = $p.Range.Text.Trim()
        if (-not $text) { continue }
        $styleName = $p.Style.NameLocal
        if ($styleName -match '(?i)标题|heading|toc|目录|title') { continue }
        if ($p.Range.Information(12)) { continue }
        $fi = [double]$p.Format.FirstLineIndent
        $fs = [double]$p.Range.Font.Size
        if ($fi -gt 0 -or ($text.Length -gt 80 -and $fs -le 14)) {
            $p.Range.Font.NameFarEast = '宋体'
            $p.Range.Font.NameAscii = 'Times New Roman'
            $p.Range.Font.NameOther = 'Times New Roman'
            $p.Range.Font.Size = 10.5
            if ($fi -gt 0) { $p.Format.FirstLineIndent = 21 }
            $p.Format.LineSpacingRule = 5
            $p.Format.LineSpacing = 15
            $bodyCount++
        }
    }

    foreach ($p in $doc.Paragraphs) {
        if ($p.Style.NameLocal -match '(?i)toc|目录') {
            $p.Format.LineSpacingRule = 5
            $p.Format.LineSpacing = 15
        }
    }
    foreach ($styleName in @('TOC 1','TOC 2','TOC 3','toc 1','toc 2','toc 3')) {
        try {
            $s = $doc.Styles.Item($styleName)
            $s.ParagraphFormat.LineSpacingRule = 5
            $s.ParagraphFormat.LineSpacing = 15
        } catch {}
    }

    $refCount = 0
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Text.Trim() -match '^\[\d+\]') {
            $p.Range.Font.NameFarEast = '宋体'
            $p.Range.Font.NameAscii = 'Times New Roman'
            $p.Range.Font.NameOther = 'Times New Roman'
            $p.Range.Font.Size = 10.5
            $p.Format.LineSpacingRule = 5
            $p.Format.LineSpacing = 15
            $p.Format.LeftIndent = 0
            $p.Format.FirstLineIndent = 0
            $p.Format.SpaceAfter = 0
            $refCount++
        }
    }

    $tableStyled = 0
    for ($i = 1; $i -le $doc.Tables.Count; $i++) {
        try {
            $doc.Tables.Item($i).Style = 'Normal Table'
            $tableStyled++
        } catch {
            try {
                $doc.Tables.Item($i).Style = '普通表格'
                $tableStyled++
            } catch {}
        }
    }

    $headingChanged = 0

    $referencePageBreakRemoved = $false
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Text.Trim() -eq '参考文献') {
            if ($p.Format.PageBreakBefore) {
                $p.Format.PageBreakBefore = 0
                $referencePageBreakRemoved = $true
            }
            break
        }
    }



    if ($doc.Sections.Count -ge 4) {
        $appendixSetup = $doc.Sections.Item(4).PageSetup
        $appendixSetup.LeftMargin = 90
        $appendixSetup.RightMargin = 90
    }

    $tocUpdated = $false
    try {
        if ($doc.TablesOfContents.Count -gt 0) {
            $doc.TablesOfContents.Item(1).Update()
            $tocUpdated = $true
        }
    } catch {}
    try { $doc.Fields.Update() } catch {}
    $doc.Repaginate()
    $doc.Save()
    $pages = $doc.ComputeStatistics(2)

    "body_paragraphs=$bodyCount"
    "references=$refCount"
    "tables_styled=$tableStyled/$($doc.Tables.Count)"
    "headings_changed=$headingChanged"
    "reference_pagebreak_removed=$referencePageBreakRemoved"
    "toc_updated=$tocUpdated"
    "pages=$pages"
    "docx=$docPath"
    "pdf=$pdfPath"
}
finally {
    if ($doc) { $doc.Close($false) }
    if ($word) { $word.Quit() }
}