# Lee lineas "origen<TAB>destino" de un fichero UTF-8 y responde "segundos<TAB>titulo<TAB>origen". Con destino, convierte a M4A con el propio Windows.
param([string]$Lista, [string]$Salida)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Storage.FileProperties.MusicProperties, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Transcoding.MediaTranscoder, Windows.Media, ContentType = WindowsRuntime]
$null = [Windows.Media.MediaProperties.MediaEncodingProfile, Windows.Media, ContentType = WindowsRuntime]
$tareas = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 }
$conValor = ($tareas | Where-Object { $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
$conAvance = ($tareas | Where-Object { $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncActionWithProgress`1' })[0]
function Esperar($op, $tipo) { $t = $conValor.MakeGenericMethod($tipo).Invoke($null, @($op)); $t.Wait(); $t.Result }
$r = foreach ($linea in [IO.File]::ReadAllLines($Lista)) {
    $de, $a = $linea -split "`t"
    try {
        $f = Esperar ([Windows.Storage.StorageFile]::GetFileFromPathAsync($de)) ([Windows.Storage.StorageFile])
        if ($a) {
            $d = Esperar ([Windows.Storage.StorageFolder]::GetFolderFromPathAsync((Split-Path $a))) ([Windows.Storage.StorageFolder])
            $o = Esperar ($d.CreateFileAsync((Split-Path $a -Leaf), [Windows.Storage.CreationCollisionOption]::ReplaceExisting)) ([Windows.Storage.StorageFile])
            $p = [Windows.Media.MediaProperties.MediaEncodingProfile]::CreateM4a([Windows.Media.MediaProperties.AudioEncodingQuality]::High)
            $x = Esperar ((New-Object Windows.Media.Transcoding.MediaTranscoder).PrepareFileTranscodeAsync($f, $o, $p)) ([Windows.Media.Transcoding.PrepareTranscodeResult])
            if (-not $x.CanTranscode) { throw $x.FailureReason }
            $conAvance.MakeGenericMethod([double]).Invoke($null, @($x.TranscodeAsync())).Wait()
            $f = $o
        }
        $m = Esperar ($f.Properties.GetMusicPropertiesAsync()) ([Windows.Storage.FileProperties.MusicProperties])
        '{0}{1}{2}' -f [int]$m.Duration.TotalSeconds, "`t", $de
    } catch { "0`t$de" }
}
[IO.File]::WriteAllLines($Salida, [string[]]@($r))
