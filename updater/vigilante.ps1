# Osta · Archivo de la colección — vigilante del juego.
# Se ejecuta oculto al iniciar sesión (tarea programada). Cuando Osta se abre o se cierra,
# lanza pipeline/update.py, que lee los guardados y publica en GitHub Pages si hay cambios.
$ErrorActionPreference = 'Continue'
$Root = Split-Path $PSScriptRoot -Parent
$Work = Join-Path $Root '.work'
$Log = Join-Path $Work 'logs\vigilante.log'
New-Item -ItemType Directory -Force (Split-Path $Log) | Out-Null

function Write-Log($msg) {
    if ((Test-Path $Log) -and (Get-Item $Log).Length -gt 1MB) { Move-Item $Log "$Log.old" -Force }
    Add-Content -Path $Log -Value ("{0}  {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg) -Encoding utf8
}

# Una sola instancia por usuario.
$mutex = New-Object System.Threading.Mutex($false, 'Local\OstaArchivoVigilante')
if (-not $mutex.WaitOne(0)) { exit 0 }

$cfg = Get-Content (Join-Path $Work 'config.json') -Raw | ConvertFrom-Json
if ($cfg.gitDir) { $env:Path = "$($cfg.gitDir);$env:Path" }
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'

function Invoke-Update($reason) {
    Write-Log "Actualizando ($reason)…"
    $p = Start-Process -FilePath $cfg.python -ArgumentList @('-X', 'utf8', "`"$Root\pipeline\update.py`"", '--sync', '--reason', "`"$reason`"") `
        -WorkingDirectory $Root -WindowStyle Hidden -PassThru -Wait
    Write-Log "Fin de la actualización (código $($p.ExitCode)). Detalle en logs\actualizador.log"
}

# Steam ha terminado de instalar una versión con la que los mods no se han probado (los datos los deja pipeline/salud.py).
function Get-UntestedBuild {
    try {
        $last = Get-Content (Join-Path $Work 'salud.json') -Raw -Encoding utf8 -ErrorAction Stop | ConvertFrom-Json
        $acf = Get-Content $last.manifiesto -Raw -ErrorAction Stop
        if ($acf -match '"StateFlags"\s+"4"' -and $acf -match '"buildid"\s+"(\d+)"' -and $Matches[1] -ne $last.build) { return $Matches[1] }
    } catch { }
}

function Test-OstaRunning {
    $games = @(Get-Process -Name 'Osta-Win64-Shipping' -ErrorAction SilentlyContinue)
    if (!$games.Count) { return $false }
    # La copia modificada, si este PC la tiene (pipeline/copia.py).
    if ($cfg.copia -and ($games | Where-Object { $_.Path -eq (Join-Path $cfg.copia 'Osta\Binaries\Win64\Osta-Win64-Shipping.exe') })) { return $true }
    try {
        $state = Get-Content (Join-Path $Work 'salud.json') -Raw -Encoding utf8 -ErrorAction Stop | ConvertFrom-Json
        $acf = Get-Content -LiteralPath $state.manifiesto -Raw -ErrorAction Stop
        if ($acf -match '"installdir"\s+"([^"]+)"') {
            $expected = Join-Path (Split-Path $state.manifiesto) "common\$($Matches[1])\Osta\Binaries\Win64\Osta-Win64-Shipping.exe"
            return [bool]($games | Where-Object { $_.Path -eq $expected })
        }
    } catch { }
    return [bool]($games | Where-Object { $_.Path -like '*\steamapps\common\*\Osta\Binaries\Win64\Osta-Win64-Shipping.exe' })
}
$tried = $null
$was = Test-OstaRunning
Write-Log "Vigilante iniciado. Juego abierto ahora: $was"
while ($true) {
    $running = Test-OstaRunning
    if ($running -and -not $was) {
        Write-Log 'Osta se ha abierto.'
        Start-Sleep -Seconds 20          # Steam ya sincronizó la nube antes de lanzar el juego
        Invoke-Update 'al abrir el juego'
    } elseif (-not $running -and $was) {
        Write-Log 'Osta se ha cerrado.'
        Start-Sleep -Seconds 25          # deja terminar el guardado y la subida a Steam Cloud
        Invoke-Update 'al cerrar el juego'
    } elseif (-not $running) {
        $build = Get-UntestedBuild
        if ($build -and $build -ne $tried) {
            $tried = $build              # un solo intento por versión; al cerrar el juego se vuelve a probar
            Write-Log "Versión nueva del juego: $build"
            Invoke-Update 'versión nueva del juego'
        }
    }
    $was = $running
    Start-Sleep -Seconds 5
}
