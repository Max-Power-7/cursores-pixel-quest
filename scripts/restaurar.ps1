<#
.SYNOPSIS
    Devuelve los cursores de Windows al esquema que había antes de aplicar.ps1.

.DESCRIPTION
    Lee respaldo-cursores.json (creado por aplicar.ps1) y reescribe sus valores en
    HKCU\Control Panel\Cursors. Si no existe el respaldo, restaura el esquema "Predeterminado de Windows".
#>
$ErrorActionPreference = "Stop"

$raiz = Split-Path $PSScriptRoot -Parent
$respaldo = Join-Path $raiz "respaldo-cursores.json"
$clave = "HKCU:\Control Panel\Cursors"

Add-Type -Namespace Cursores -Name Nativo -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("user32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
public static extern bool SystemParametersInfo(uint accion, uint parametro, System.IntPtr valor, uint banderas);
'@

if (Test-Path $respaldo) {
    # 1. Reponer cada valor guardado (las claves que estaban vacías se dejan vacías).
    $datos = Get-Content $respaldo -Raw | ConvertFrom-Json
    foreach ($p in $datos.PSObject.Properties) {
        if ($p.Name -eq "Scheme Source") {
            Set-ItemProperty -Path $clave -Name $p.Name -Value ([int]$p.Value) -Type DWord
        } else {
            Set-ItemProperty -Path $clave -Name $p.Name -Value ([string]$p.Value)
        }
    }
    Write-Host "Esquema anterior restaurado desde $respaldo"
} else {
    Write-Host "No hay respaldo; se aplica el esquema predeterminado de Windows."
    $base = "C:\Windows\Cursors\"
    $defecto = @{
        Arrow = "aero_arrow.cur"; Help = "aero_helpsel.cur"; AppStarting = "aero_working.ani"; Wait = "aero_busy.ani"
        Crosshair = ""; IBeam = ""; NWPen = "aero_pen.cur"; No = "aero_unavail.cur"; SizeNS = "aero_ns.cur"
        SizeWE = "aero_ew.cur"; SizeNWSE = "aero_nwse.cur"; SizeNESW = "aero_nesw.cur"; SizeAll = "aero_move.cur"
        UpArrow = "aero_up.cur"; Hand = "aero_link.cur"; Pin = "aero_pin.cur"; Person = "aero_person.cur"
    }
    foreach ($k in $defecto.Keys) {
        $valor = if ($defecto[$k]) { $base + $defecto[$k] } else { "" }
        Set-ItemProperty -Path $clave -Name $k -Value $valor
    }
    Set-ItemProperty -Path $clave -Name "(default)" -Value "Predeterminado de Windows"
    Set-ItemProperty -Path $clave -Name "Scheme Source" -Value 2 -Type DWord
}

# 2. Avisar al sistema para que recargue los cursores.
[void][Cursores.Nativo]::SystemParametersInfo(0x57, 0, [IntPtr]::Zero, 0x03)  # SPI_SETCURSORS
