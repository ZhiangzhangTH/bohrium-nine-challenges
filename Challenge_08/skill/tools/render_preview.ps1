<#
render_preview.ps1 — real PPTX -> PDF + per-slide PNG preview (local fallback).

Purpose
  The official runtime provides the `office-renderer` tool. This script is the
  local (Windows + Microsoft PowerPoint COM) fallback used to produce a REAL
  rendered preview for inspection, not a hand-drawn imitation. It never
  fabricates a preview: if PowerPoint is unavailable it writes
  render_check.json with renderer_available=false and exits 3.

Usage
  pwsh -File skill/tools/render_preview.ps1 -Pptx out/presentation.pptx -OutDir out

Outputs (inside -OutDir)
  presentation.pdf        real PDF export (one page per slide)
  preview/slide-01.png    per-slide raster preview (default 1600x900)
  render_check.json       renderer, availability, files, slide count, errors

Exit codes
  0  rendered (PDF + at least one PNG)
  1  renderer present but export failed
  2  invalid input (missing pptx)
  3  no renderer available (COM/PowerPoint not installed)
#>
param(
    [Parameter(Mandatory = $true)][string]$Pptx,
    [Parameter(Mandatory = $true)][string]$OutDir,
    [int]$Width = 1600,
    [int]$Height = 900
)

$ErrorActionPreference = "Stop"

function Write-RenderCheck {
    param(
        [string]$Path,
        [bool]$Available,
        [string]$Renderer,
        [string]$Pdf,
        [string[]]$Previews,
        [int]$NSlides,
        [string[]]$Errors
    )
    $obj = [ordered]@{
        renderer             = $Renderer
        renderer_available   = $Available
        pptx                 = [System.IO.Path]::GetFileName($Path)
        pdf                  = $Pdf
        previews             = $Previews
        n_slides             = $NSlides
        preview_width_px     = $Width
        preview_height_px    = $Height
        rendered_at          = (Get-Date).ToUniversalTime().ToString("o")
        errors               = $Errors
    }
    $json = $obj | ConvertTo-Json -Depth 5
    $target = Join-Path $OutDir "render_check.json"
    [System.IO.File]::WriteAllText($target, $json, (New-Object System.Text.UTF8Encoding($false)))
}

$Pptx = [System.IO.Path]::GetFullPath($Pptx)
$OutDir = [System.IO.Path]::GetFullPath($OutDir)
New-Item -ItemType Directory -Force $OutDir | Out-Null
$previewDir = Join-Path $OutDir "preview"
New-Item -ItemType Directory -Force $previewDir | Out-Null

if (-not (Test-Path -LiteralPath $Pptx)) {
    Write-RenderCheck -Path $Pptx -Available $false -Renderer "" -Pdf "" -Previews @() -NSlides 0 -Errors @("pptx not found")
    Write-Error "pptx not found: $Pptx"
    exit 2
}

$pdfPath = Join-Path $OutDir "presentation.pdf"
$ppt = $null
$pres = $null
$slides = 0
$made = @()
$errs = @()

try {
    $ppt = New-Object -ComObject PowerPoint.Application
} catch {
    Write-RenderCheck -Path $Pptx -Available $false -Renderer "" -Pdf "" -Previews @() -NSlides 0 -Errors @("PowerPoint COM unavailable: $($_.Exception.Message)")
    Write-Warning "office renderer unavailable: $($_.Exception.Message)"
    exit 3
}

try {
    # ReadOnly, Untitled=false, WithWindow=false -> no UI, no lock on the source.
    $pres = $ppt.Presentations.Open($Pptx, $true, $false, $false)
    $slides = [int]$pres.Slides.Count
    $pres.SaveAs($pdfPath, 32)  # ppSaveAsPDF
    for ($i = 1; $i -le $slides; $i++) {
        $out = Join-Path $previewDir ("slide-{0:D2}.png" -f $i)
        $pres.Slides.Item($i).Export($out, "PNG", $Width, $Height)
        if (Test-Path -LiteralPath $out) { $made += ("preview/" + [System.IO.Path]::GetFileName($out)) }
    }
} catch {
    $errs += $_.Exception.Message
} finally {
    if ($pres) { try { $pres.Close() } catch {} }
    if ($ppt) { try { $ppt.Quit() } catch {} }
    foreach ($o in @($pres, $ppt)) {
        if ($o -and [System.Runtime.InteropServices.Marshal]::IsComObject($o)) {
            [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($o)
        }
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}

$pdfOk = (Test-Path -LiteralPath $pdfPath) -and ((Get-Item -LiteralPath $pdfPath).Length -gt 0)
$ok = $pdfOk -and ($made.Count -eq $slides) -and ($errs.Count -eq 0)
Write-RenderCheck -Path $Pptx -Available $true -Renderer "Microsoft PowerPoint COM (16.0)" `
    -Pdf $(if ($pdfOk) { "presentation.pdf" } else { "" }) -Previews $made -NSlides $slides -Errors $errs

if ($ok) {
    Write-Output ("rendered {0} slides -> {1}" -f $slides, $pdfPath)
    exit 0
}
Write-Error ("render failed: pdf={0} previews={1}/{2} errors={3}" -f $pdfOk, $made.Count, $slides, ($errs -join "; "))
exit 1
