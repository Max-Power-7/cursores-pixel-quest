<#
.SYNOPSIS
    Aplica los cursores animados "Pixel Quest" en Windows para el usuario actual.

.DESCRIPTION
    1. Verifica que cada .ani de cursores\ exista y que Windows pueda cargarlo (LoadCursorFromFile).
    2. Guarda un respaldo del esquema actual en respaldo-cursores.json (solo la primera vez, para no
       pisar el esquema original con uno ya modificado).
    3. Escribe las rutas en HKCU\Control Panel\Cursors y avisa al sistema (SPI_SETCURSORS) para que
       el cambio se vea al instante, sin reiniciar sesión.
    No requiere permisos de administrador. Para volver atrás, usar restaurar.ps1.
#>
$ErrorActionPreference = "Stop"

# Carpeta del proyecto (un nivel por encima de scripts\); no depende del directorio actual.
$raiz = Split-Path $PSScriptRoot -Parent
$carpeta = Join-Path $raiz "cursores"
$respaldo = Join-Path $raiz "respaldo-cursores.json"
$clave = "HKCU:\Control Panel\Cursors"

# Archivo .ani de cada papel del cursor en el registro de Windows.
$mapa = [ordered]@{
    Arrow       = "normal.ani"
    Help        = "ayuda.ani"
    AppStarting = "segundo-plano.ani"
    Wait        = "ocupado.ani"
    Crosshair   = "precision.ani"
    IBeam       = "texto.ani"
    NWPen       = "escritura.ani"
    No          = "no-disponible.ani"
    SizeNS      = "redim-vertical.ani"
    SizeWE      = "redim-horizontal.ani"
    SizeNWSE    = "redim-diagonal-1.ani"
    SizeNESW    = "redim-diagonal-2.ani"
    SizeAll     = "mover.ani"
    UpArrow     = "arriba.ani"
    Hand        = "enlace.ani"
    Pin         = "ubicacion.ani"
    Person      = "persona.ani"
}

Add-Type -Namespace Cursores -Name Nativo -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("user32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
public static extern System.IntPtr LoadCursorFromFile(string archivo);
[System.Runtime.InteropServices.DllImport("user32.dll")]
public static extern bool DestroyCursor(System.IntPtr cursor);
[System.Runtime.InteropServices.DllImport("user32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
public static extern bool SystemParametersInfo(uint accion, uint parametro, System.IntPtr valor, uint banderas);
'@

# 1. Validar los archivos antes de tocar el registro.
foreach ($par in $mapa.GetEnumerator()) {
    $ruta = Join-Path $carpeta $par.Value
    if (-not (Test-Path $ruta)) { throw "Falta $ruta. Ejecuta generar.py primero." }
    $manejador = [Cursores.Nativo]::LoadCursorFromFile($ruta)
    if ($manejador -eq [IntPtr]::Zero) { throw "Windows no pudo cargar $ruta" }
    [void][Cursores.Nativo]::DestroyCursor($manejador)
}

# 2. Respaldar el esquema actual una sola vez.
if (-not (Test-Path $respaldo)) {
    $actual = Get-ItemProperty $clave
    $copia = [ordered]@{ "(default)" = $actual."(default)"; "Scheme Source" = $actual."Scheme Source" }
    foreach ($nombre in $mapa.Keys) { $copia[$nombre] = $actual.$nombre }
    $copia | ConvertTo-Json | Set-Content -Path $respaldo -Encoding UTF8
    Write-Host "Respaldo guardado en $respaldo"
}

# 3. Escribir el esquema nuevo y avisar al sistema.
foreach ($par in $mapa.GetEnumerator()) {
    Set-ItemProperty -Path $clave -Name $par.Key -Value (Join-Path $carpeta $par.Value)
}
Set-ItemProperty -Path $clave -Name "(default)" -Value "Pixel Quest"
Set-ItemProperty -Path $clave -Name "Scheme Source" -Value 1 -Type DWord
[void][Cursores.Nativo]::SystemParametersInfo(0x57, 0, [IntPtr]::Zero, 0x03)  # SPI_SETCURSORS
Write-Host "Cursores Pixel Quest aplicados. Para volver al esquema anterior: .\scripts\restaurar.ps1"
