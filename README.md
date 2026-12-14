# Cursores Pixel Quest

Esquema completo de cursores animados para Windows 10 y 11 con temática de videojuegos: una espada como puntero, monedas que giran, mira de neón, lápiz mágico… Son 17 cursores `.ani`, uno por cada papel del sistema. Todo el arte está dibujado por código (Python + Pillow), sin recursos de terceros.

![Vista previa de los cursores](vista-previa/hoja.png)

| Papel de Windows | Cursor | Animación |
| --- | --- | --- |
| Normal | Espada | Destello que recorre la hoja y gema que late |
| Ayuda | Puntero dorado + bloque «?» | El bloque flota |
| Segundo plano | Puntero pequeño + moneda | Moneda giratoria |
| Ocupado | Moneda | Gira sobre su eje |
| Precisión | Mira neón | El aro late |
| Texto | I neón | Brillo que late |
| Escritura | Lápiz mágico | Chispa en la punta |
| No disponible | Prohibido rojo | Pulsa |
| Redimensionar (4) | Doble flecha | Las puntas entran y salen |
| Mover | Cuatro flechas | Se expanden y contraen |
| Arriba | Flecha verde | Rebota |
| Enlace | Puntero dorado | Chispas orbitando |
| Ubicación | Marcador de mapa | Salta con sombra |
| Persona | Puntero + avatar | El avatar cambia de color |

## Instalar

1. Descarga este repositorio (**Code → Download ZIP**) y descomprímelo en una carpeta que no vayas a mover.
2. Abre PowerShell en esa carpeta y ejecuta:

    ```powershell
    powershell -ExecutionPolicy Bypass -File .\scripts\aplicar.ps1
    ```

No pide administrador y el cambio se ve al instante. Windows queda apuntando a los `.ani` de la carpeta `cursores\`: si la mueves o la borras, vuelve a ejecutar el script.

## Volver a los cursores de antes

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\restaurar.ps1
```

## Regenerarlos o cambiarlos

`generar.py` dibuja todos los cursores. Necesita Python 3 y Pillow (`pip install pillow`).

## De dónde sale

Forma parte de **Pol Otaku**, mi revista personal: https://pol-otaku.onrender.com/recursos/

Idea y desarrollo: **Jean Paul Luna Flores**. Hecho con ayuda de Claude Code.
