<#
.SYNOPSIS
  Split a generated art sheet into one transparent PNG per object.

.DESCRIPTION
  Generators return a grid or row of objects on a white background, usually as JPEG
  with no alpha. This cuts the white, finds each object by projection (row bands
  first, then columns within each band), crops it to its own content and writes a
  named PNG.

  Projection beats a fixed grid split because objects are rarely centred in even
  cells - a wide one bleeds into its neighbour's column and gets clipped.

  Note for animation frames: each frame is cropped to its own content, so poses of
  different heights produce different sized PNGs. Align them with sprite pivots
  afterwards, or the character jumps between frames.

.PARAMETER Source
  The sheet to split.

.PARAMETER Destination
  Folder for the PNGs. Created if missing.

.PARAMETER Names
  Comma-separated names in reading order (left to right, top to bottom). Extras are
  named prop0, prop1, ...

.PARAMETER WhiteCut
  Channel minimum at or above which a pixel counts as background. Default 248.
  Keep it high: pale content like bone or cloth sits close to white, and a lower
  value punches holes through it.

.PARAMETER ColumnsFirst
  Split by columns first, then by rows inside each column. Use this when the rows
  touch vertically - a raised wing in the top row overlapping the bottom row leaves
  no clean horizontal gap, so the default row-first pass merges each column into one
  tall object. If the run reports fewer objects than you expect, this is why.

  Reading order changes with it: column by column, top to bottom within each column.

.EXAMPLE
  powershell -File segment_sheet.ps1 -Source sheet.jpg -Destination .\out -Names "hover,dive,brake"

.EXAMPLE
  powershell -File segment_sheet.ps1 -Source sheet.jpg -Destination .\out -ColumnsFirst -Names "a,b,c,d,e,f"
#>

param(
  [Parameter(Mandatory = $true)] [string] $Source,
  [Parameter(Mandatory = $true)] [string] $Destination,
  [string] $Names = "",
  [int]    $WhiteCut = 248,
  [int]    $MinObjectSize = 40,
  [switch] $ColumnsFirst
)

Add-Type -AssemblyName System.Drawing

if (-not (Test-Path $Source)) { Write-Error "Source not found: $Source"; exit 1 }
New-Item -ItemType Directory -Force $Destination | Out-Null

$bmp = New-Object System.Drawing.Bitmap($Source)
$W = $bmp.Width; $H = $bmp.Height
Write-Output "sheet ${W}x${H}"

$d = $bmp.LockBits(
  (New-Object System.Drawing.Rectangle(0, 0, $W, $H)),
  [System.Drawing.Imaging.ImageLockMode]::ReadOnly,
  [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)

$px = New-Object byte[] ($d.Stride * $H)
[System.Runtime.InteropServices.Marshal]::Copy($d.Scan0, $px, 0, $px.Length)
$bmp.UnlockBits($d)
$stride = $d.Stride

# Soft ramp rather than a hard cut, so anti-aliased edges do not come out jagged.
$soft = 13
$alpha = New-Object byte[] ($W * $H)
for ($y = 0; $y -lt $H; $y++) {
  $r0 = $y * $stride; $a0 = $y * $W
  for ($x = 0; $x -lt $W; $x++) {
    $i = $r0 + $x * 4
    $mn = [Math]::Min($px[$i], [Math]::Min($px[$i + 1], $px[$i + 2]))
    if ($mn -ge $WhiteCut) { $alpha[$a0 + $x] = 0 }
    elseif ($mn -le ($WhiteCut - $soft)) { $alpha[$a0 + $x] = 255 }
    else { $alpha[$a0 + $x] = [byte]([int](255 * ($WhiteCut - $mn) / $soft)) }
  }
}

# Occupancy along one axis, as runs wide enough to be a real object.
function Get-Bands {
  param($Occupied, $Length, $MinSize)

  $s = New-Object System.Collections.ArrayList
  $e = New-Object System.Collections.ArrayList
  $cur = -1

  for ($i = 0; $i -lt $Length; $i++) {
    if ($Occupied[$i] -and $cur -lt 0) { $cur = $i }
    if (-not $Occupied[$i] -and $cur -ge 0) {
      if (($i - $cur) -gt $MinSize) { [void]$s.Add($cur); [void]$e.Add($i - 1) }
      $cur = -1
    }
  }
  if ($cur -ge 0) { [void]$s.Add($cur); [void]$e.Add($Length - 1) }

  return @{ Start = $s; End = $e }
}

# Outer axis: rows by default, columns when the rows touch each other.
$outerLen = if ($ColumnsFirst) { $W } else { $H }
$innerLen = if ($ColumnsFirst) { $H } else { $W }

$outerUsed = New-Object bool[] $outerLen
for ($o = 0; $o -lt $outerLen; $o++) {
  for ($i = 0; $i -lt $innerLen; $i++) {
    $idx = if ($ColumnsFirst) { $i * $W + $o } else { $o * $W + $i }
    if ($alpha[$idx] -gt 30) { $outerUsed[$o] = $true; break }
  }
}

$outer = Get-Bands $outerUsed $outerLen $MinObjectSize
Write-Output (("{0} bands: " -f $(if ($ColumnsFirst) { "column" } else { "row" })) + $outer.Start.Count)

$nameList = if ($Names) { $Names.Split(',') | ForEach-Object { $_.Trim() } } else { @() }
$n = 0

for ($b = 0; $b -lt $outer.Start.Count; $b++) {
  $o0 = $outer.Start[$b]; $o1 = $outer.End[$b]

  # Inner runs, restricted to this band so neighbouring bands cannot merge in.
  $innerUsed = New-Object bool[] $innerLen
  for ($i = 0; $i -lt $innerLen; $i++) {
    for ($o = $o0; $o -le $o1; $o++) {
      $idx = if ($ColumnsFirst) { $i * $W + $o } else { $o * $W + $i }
      if ($alpha[$idx] -gt 30) { $innerUsed[$i] = $true; break }
    }
  }

  $inner = Get-Bands $innerUsed $innerLen $MinObjectSize

  for ($k = 0; $k -lt $inner.Start.Count; $k++) {
    if ($ColumnsFirst) {
      $x0 = $o0; $x1 = $o1
      $ty = $inner.Start[$k]; $by = $inner.End[$k]

      # Tighten horizontally to this object.
      $nx0 = $x1; $nx1 = $x0
      for ($xx = $x0; $xx -le $x1; $xx++) {
        for ($yy = $ty; $yy -le $by; $yy++) {
          if ($alpha[$yy * $W + $xx] -gt 30) {
            if ($xx -lt $nx0) { $nx0 = $xx }
            if ($xx -gt $nx1) { $nx1 = $xx }
            break
          }
        }
      }
      $x0 = $nx0; $x1 = $nx1
    }
    else {
      $x0 = $inner.Start[$k]; $x1 = $inner.End[$k]
      $ty = $o1; $by = $o0

      # Tighten vertically to this object, not to the whole band.
      for ($yy = $o0; $yy -le $o1; $yy++) {
        for ($xx = $x0; $xx -le $x1; $xx++) {
          if ($alpha[$yy * $W + $xx] -gt 30) {
            if ($yy -lt $ty) { $ty = $yy }
            if ($yy -gt $by) { $by = $yy }
            break
          }
        }
      }
    }

    $cw = $x1 - $x0 + 1; $ch = $by - $ty + 1
    $out = New-Object System.Drawing.Bitmap($cw, $ch, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)

    for ($yy = 0; $yy -lt $ch; $yy++) {
      for ($xx = 0; $xx -lt $cw; $xx++) {
        $i = ($ty + $yy) * $stride + ($x0 + $xx) * 4
        $out.SetPixel($xx, $yy, [System.Drawing.Color]::FromArgb(
          $alpha[($ty + $yy) * $W + ($x0 + $xx)], $px[$i + 2], $px[$i + 1], $px[$i]))
      }
    }

    $nm = if ($n -lt $nameList.Count) { $nameList[$n] } else { "prop$n" }
    $out.Save((Join-Path $Destination "$nm.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $out.Dispose()

    Write-Output ("  {0,-14} {1}x{2}" -f $nm, $cw, $ch)
    $n++
  }
}

Write-Output "extracted $n objects"
