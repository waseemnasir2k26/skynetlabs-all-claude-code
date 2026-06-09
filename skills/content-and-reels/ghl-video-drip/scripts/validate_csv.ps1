# Validate a GHL video-drip CSV: every record must have 39 fields.
# Import-Csv FAILS on this file (duplicate "type" header) — use TextFieldParser.
param([Parameter(Mandatory=$true)][string]$Path)

Add-Type -AssemblyName Microsoft.VisualBasic
$p = New-Object Microsoft.VisualBasic.FileIO.TextFieldParser($Path)
$p.TextFieldType = [Microsoft.VisualBasic.FileIO.FieldType]::Delimited
$p.SetDelimiters(',')

$i = 0; $bad = 0
while (-not $p.EndOfData) {
    $row = $p.ReadFields(); $i++
    if ($i -le 2) {
        Write-Output ("hdr{0}: {1} fields" -f $i, $row.Count)
        if ($row.Count -ne 39) { $bad++; Write-Output "  !! header not 39" }
    } else {
        $tag = if ($row[5].Length -ge 12) { $row[5].Substring($row[5].Length-12) } else { $row[5] }
        Write-Output ("rec{0}: {1} fields | {2} | vid=...{3} | yt={4}" -f ($i-2), $row.Count, $row[0], $tag, $row[25])
        if ($row.Count -ne 39) { $bad++; Write-Output "  !! NOT 39 fields" }
        if ([string]::IsNullOrWhiteSpace($row[5])) { $bad++; Write-Output "  !! videoUrls (col6) EMPTY" }
    }
}
$p.Close()
Write-Output ("TOTAL records: {0} | problems: {1}" -f ($i-2), $bad)
if ($bad -gt 0) { exit 1 } else { Write-Output "VALID"; exit 0 }
