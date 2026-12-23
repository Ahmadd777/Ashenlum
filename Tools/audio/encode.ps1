# Turns every .wav in a folder into an .mp3 with the encoder Windows already has.
param([string]$From, [string]$To, [int]$Kbps = 192)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Transcoding.MediaTranscoder, Windows.Media, ContentType = WindowsRuntime]
$null = [Windows.Media.MediaProperties.MediaEncodingProfile, Windows.Media, ContentType = WindowsRuntime]
$methods = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 }
$ofResult = ($methods | Where-Object { $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
$ofProgress = ($methods | Where-Object { $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncActionWithProgress`1' })[0]
function Wait-Result($op, $type) { $t = $ofResult.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(); $t.Result }
$out = (New-Item -ItemType Directory -Force $To).FullName
$folder = Wait-Result ([Windows.Storage.StorageFolder, Windows.Storage, ContentType = WindowsRuntime]::GetFolderFromPathAsync($out)) ([Windows.Storage.StorageFolder])
foreach ($wav in Get-ChildItem $From -Filter *.wav) {
    $source = Wait-Result ([Windows.Storage.StorageFile]::GetFileFromPathAsync($wav.FullName)) ([Windows.Storage.StorageFile])
    $target = Wait-Result ($folder.CreateFileAsync($wav.BaseName + '.mp3', [Windows.Storage.CreationCollisionOption]::ReplaceExisting)) ([Windows.Storage.StorageFile])
    $profile = [Windows.Media.MediaProperties.MediaEncodingProfile]::CreateMp3([Windows.Media.MediaProperties.AudioEncodingQuality]::High)
    $profile.Audio.Bitrate = $Kbps * 1000
    $job = Wait-Result ((New-Object Windows.Media.Transcoding.MediaTranscoder).PrepareFileTranscodeAsync($source, $target, $profile)) ([Windows.Media.Transcoding.PrepareTranscodeResult])
    if (-not $job.CanTranscode) { throw "$($wav.Name): $($job.FailureReason)" }
    $ofProgress.MakeGenericMethod([double]).Invoke($null, @($job.TranscodeAsync())).Wait()
    "{0} {1:n0} KB" -f $wav.BaseName, ((Get-Item (Join-Path $out ($wav.BaseName + '.mp3'))).Length / 1KB)
}
