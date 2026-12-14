"""
Generador de cursores animados 2D con temática de videojuegos ("Pixel Quest").

Todo el arte se dibuja por código (Pillow), así que los cursores son originales: sin sprites ni
recursos de terceros. Cada cursor se exporta como .ani (RIFF/ACON) con sus fotogramas en formato
.cur de 32 bits (BGRA + máscara AND vacía), compatible con Windows 11.

Uso:
    .venv\\Scripts\\python.exe generar.py            # genera cursores/*.ani y vista-previa/*.png
"""

import math
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Tamaño final de cada fotograma (píxeles) y factor de supermuestreo para suavizar los bordes.
SIZE = 32
SS = 8
RAIZ = Path(__file__).parent
SALIDA = RAIZ / "cursores"
PREVIEW = RAIZ / "vista-previa"

# Paleta del tema.
CONTORNO = (10, 14, 40, 255)
ACERO = (196, 244, 255, 255)
ACERO_SOMBRA = (110, 190, 235, 255)
ORO = (255, 196, 40, 255)
ORO_SOMBRA = (230, 130, 20, 255)
MORADO = (140, 70, 255, 255)
ROJO = (255, 61, 110, 255)
VERDE = (57, 255, 136, 255)
MAGENTA = (255, 64, 200, 255)
CIAN = (40, 220, 255, 255)
BLANCO = (255, 255, 255, 255)


# ---------------------------------------------------------------------------
# Utilidades de dibujo
# ---------------------------------------------------------------------------


def lienzo():
    """Crea un lienzo transparente a escala de supermuestreo."""
    return Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))


def s(valor):
    """Convierte una coordenada o longitud en píxeles finales a la escala del lienzo."""
    return valor * SS


def pts(lista):
    """Convierte una lista de puntos (x, y) a la escala del lienzo."""
    return [(x * SS, y * SS) for x, y in lista]


def con_contorno(capa, grosor=1.1):
    """
    Añade un contorno oscuro alrededor de lo dibujado y reduce al tamaño final.
    El contorno garantiza buena visibilidad tanto sobre fondos claros como oscuros.
    """
    alfa = capa.getchannel("A")
    k = int(grosor * SS) * 2 + 1
    borde = alfa.filter(ImageFilter.MaxFilter(k))
    base = Image.new("RGBA", capa.size, CONTORNO)
    base.putalpha(borde)
    base.alpha_composite(capa)
    return base.resize((SIZE, SIZE), Image.LANCZOS)


def brillo(capa, centro, radio, color=BLANCO):
    """Dibuja un destello en forma de estrella de cuatro puntas con un núcleo brillante."""
    d = ImageDraw.Draw(capa)
    cx, cy = centro
    r = radio
    estrella = [
        (cx, cy - r),
        (cx + r * 0.22, cy - r * 0.22),
        (cx + r, cy),
        (cx + r * 0.22, cy + r * 0.22),
        (cx, cy + r),
        (cx - r * 0.22, cy + r * 0.22),
        (cx - r, cy),
        (cx - r * 0.22, cy - r * 0.22),
    ]
    d.polygon(pts(estrella), fill=color)


def espada_punto(tip, u, v):
    """Punto de la espada en coordenadas locales: u a lo largo de la diagonal, v perpendicular."""
    k = math.sqrt(0.5)
    return (tip[0] + (u + v) * k, tip[1] + (u - v) * k)


def puntero_dorado(escala=1.0, desplazar=(0, 0), tono=ORO, sombra=ORO_SOMBRA):
    """Capa con el puntero clásico dorado (usado por Enlace, Ayuda, Segundo plano y Persona)."""
    capa = lienzo()
    d = ImageDraw.Draw(capa)
    base = [(1.5, 1.5), (1.5, 23), (7, 18), (11, 27), (14.5, 25.5), (10.5, 17), (17.5, 17)]
    forma = [(x * escala + desplazar[0], y * escala + desplazar[1]) for x, y in base]
    d.polygon(pts(forma), fill=tono)
    # Medio puntero más oscuro para dar volumen.
    mitad = [forma[0], forma[1], forma[2], forma[5], forma[6]]
    d.polygon(pts([mitad[0], mitad[1], mitad[2], (mitad[0][0] + (mitad[4][0] - mitad[0][0]) * 0.3, mitad[2][1])]), fill=sombra)
    return capa


def moneda(capa, centro, radio, fase):
    """Dibuja una moneda girando sobre su eje vertical; `fase` va de 0 a 2π."""
    d = ImageDraw.Draw(capa)
    cx, cy = centro
    ancho = abs(math.cos(fase)) * radio
    if ancho < radio * 0.14:
        # De canto: un rectángulo estrecho.
        d.rectangle(pts([(cx - radio * 0.14, cy - radio), (cx + radio * 0.14, cy + radio)]), fill=ORO_SOMBRA)
        return
    d.ellipse(pts([(cx - ancho, cy - radio), (cx + ancho, cy + radio)]), fill=ORO_SOMBRA)
    d.ellipse(pts([(cx - ancho * 0.88, cy - radio * 0.88), (cx + ancho * 0.88, cy + radio * 0.88)]), fill=ORO)
    if ancho > radio * 0.5:
        # Ranura central de la moneda, solo visible cuando se ve de frente.
        d.rectangle(
            pts([(cx - ancho * 0.12, cy - radio * 0.5), (cx + ancho * 0.12, cy + radio * 0.5)]), fill=ORO_SOMBRA
        )


def flecha_vertical(capa, centro, largo, ancho, arriba=True, color=MAGENTA):
    """Dibuja una punta de flecha apuntando hacia arriba o hacia abajo."""
    d = ImageDraw.Draw(capa)
    cx, cy = centro
    sgn = -1 if arriba else 1
    d.polygon(pts([(cx, cy + sgn * largo), (cx - ancho, cy), (cx + ancho, cy)]), fill=color)


# ---------------------------------------------------------------------------
# Cursores: cada función devuelve (lista de fotogramas, punto activo (x, y), jiffies por fotograma)
# ---------------------------------------------------------------------------


def c_normal():
    """Espada con un destello que recorre la hoja y una gema que late en el pomo."""
    cuadros = []
    n = 14
    tip = (1.6, 1.6)
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        hoja = [(0, 0), (4, -2.4), (17, -2.4), (17, 2.4), (4, 2.4)]
        d.polygon(pts([espada_punto(tip, u, v) for u, v in hoja]), fill=ACERO)
        # Canal central más oscuro para simular el filo.
        d.polygon(pts([espada_punto(tip, u, v) for u, v in [(4, 0), (17, 0), (17, 2.4), (4, 2.4)]]), fill=ACERO_SOMBRA)
        # Guarda y empuñadura.
        d.polygon(pts([espada_punto(tip, u, v) for u, v in [(17, -6.2), (19.6, -6.2), (19.6, 6.2), (17, 6.2)]]), fill=ORO)
        d.polygon(pts([espada_punto(tip, u, v) for u, v in [(19.6, -1.5), (25, -1.5), (25, 1.5), (19.6, 1.5)]]), fill=MORADO)
        gx, gy = espada_punto(tip, 26.6, 0)
        late = 2.0 + 0.5 * math.sin(i / n * 2 * math.pi)
        d.ellipse(pts([(gx - late, gy - late), (gx + late, gy + late)]), fill=ROJO)
        # Destello que viaja de la punta a la guarda y se apaga en el resto del ciclo.
        if i < 9:
            u = 2 + i * 1.8
            brillo(capa, espada_punto(tip, u, 0), 3.2 + (1.2 if i % 2 == 0 else 0))
        cuadros.append(con_contorno(capa))
    return cuadros, (1, 1), 5


def c_enlace():
    """Puntero dorado con tres chispas orbitando la punta."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = puntero_dorado()
        for k in range(3):
            ang = (i / n + k / 3) * 2 * math.pi
            brillo(capa, (9 + 7.5 * math.cos(ang), 9 + 7.5 * math.sin(ang)), 2.2, VERDE if k == 0 else BLANCO)
        cuadros.append(con_contorno(capa))
    return cuadros, (2, 2), 5


def c_ocupado():
    """Moneda girando (como las de los plataformas clásicos)."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = lienzo()
        moneda(capa, (16, 16), 12, i / n * 2 * math.pi)
        cuadros.append(con_contorno(capa))
    return cuadros, (16, 16), 4


def c_segundo_plano():
    """Puntero pequeño con una moneda giratoria en la esquina inferior derecha."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = puntero_dorado(escala=0.75)
        moneda(capa, (23, 23), 7, i / n * 2 * math.pi)
        cuadros.append(con_contorno(capa))
    return cuadros, (2, 2), 4


def c_precision():
    """Mira de francotirador de color neón con el aro que late y las marcas que giran un poco."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        r = 9 + 1.6 * math.sin(i / n * 2 * math.pi)
        d.ellipse(pts([(16 - r, 16 - r), (16 + r, 16 + r)]), outline=VERDE, width=int(s(1.6)))
        # Cuatro marcas a los lados que entran y salen con el latido.
        sal = 2.4 + 1.2 * math.sin(i / n * 2 * math.pi)
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            x0, y0 = 16 + dx * (r - 1.5), 16 + dy * (r - 1.5)
            x1, y1 = 16 + dx * (r + sal + 2.5), 16 + dy * (r + sal + 2.5)
            d.line(pts([(x0, y0), (x1, y1)]), fill=VERDE, width=int(s(1.6)))
        d.ellipse(pts([(15, 15), (17, 17)]), fill=ROJO)
        cuadros.append(con_contorno(capa))
    return cuadros, (16, 16), 4


def c_texto():
    """Cursor de texto en forma de I con brillo neón que late."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        mezcla = 0.5 + 0.5 * math.sin(i / n * 2 * math.pi)
        color = tuple(int(CIAN[c] * (0.65 + 0.35 * mezcla) + 255 * (0.35 * (1 - mezcla)) * (c < 3)) for c in range(4))
        color = tuple(min(255, v) for v in color)
        d.rectangle(pts([(14.8, 5), (17.2, 27)]), fill=color)
        d.rectangle(pts([(11, 4), (21, 6.2)]), fill=color)
        d.rectangle(pts([(11, 25.8), (21, 28)]), fill=color)
        cuadros.append(con_contorno(capa))
    return cuadros, (16, 16), 5


def c_escritura():
    """Lápiz mágico apuntando abajo a la izquierda con una chispa en la punta."""
    cuadros = []
    n = 10
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        tip = (2.2, 29.8)
        # Eje de la punta (abajo-izquierda) hacia el extremo (arriba-derecha).
        k = math.sqrt(0.5)

        def p(u, v):
            return (tip[0] + (u - v) * k, tip[1] - (u + v) * k)

        d.polygon(pts([p(0, 0), p(5, -2.6), p(5, 2.6)]), fill=(255, 220, 170, 255))
        d.polygon(pts([p(5, -2.6), p(21, -2.6), p(21, 2.6), p(5, 2.6)]), fill=ORO)
        d.polygon(pts([p(5, 0), p(21, 0), p(21, 2.6), p(5, 2.6)]), fill=ORO_SOMBRA)
        d.polygon(pts([p(21, -2.6), p(24.5, -2.6), p(24.5, 2.6), p(21, 2.6)]), fill=MORADO)
        d.polygon(pts([p(0, 0), p(1.6, -0.9), p(1.6, 0.9)]), fill=CONTORNO)
        if i % 2 == 0:
            brillo(capa, (tip[0] + 2.5, tip[1] - 2.5), 2.6 + 0.4 * (i % 4 == 0), CIAN)
        cuadros.append(con_contorno(capa))
    return cuadros, (2, 29), 5


def c_no_disponible():
    """Círculo con barra diagonal rojo que pulsa, como una señal de prohibido de arcade."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        r = 11 + 0.9 * math.sin(i / n * 2 * math.pi)
        d.ellipse(pts([(16 - r, 16 - r), (16 + r, 16 + r)]), outline=ROJO, width=int(s(3.2)))
        a = r * math.sqrt(0.5)
        d.line(pts([(16 - a, 16 - a), (16 + a, 16 + a)]), fill=ROJO, width=int(s(3.2)))
        cuadros.append(con_contorno(capa))
    return cuadros, (16, 16), 5


def c_ayuda():
    """Puntero dorado con un bloque «?» que flota arriba a la derecha."""
    fuente = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(s(11)))
    cuadros = []
    n = 12
    for i in range(n):
        capa = puntero_dorado(escala=0.85)
        d = ImageDraw.Draw(capa)
        dy = 1.6 * math.sin(i / n * 2 * math.pi)
        x0, y0 = 16, 4 + dy
        d.rectangle(pts([(x0, y0), (x0 + 13, y0 + 13)]), fill=ORO)
        d.rectangle(pts([(x0 + 1.2, y0 + 1.2), (x0 + 11.8, y0 + 11.8)]), fill=ORO_SOMBRA)
        d.text(((x0 + 6.5) * SS, (y0 + 6.8) * SS), "?", font=fuente, fill=BLANCO, anchor="mm")
        cuadros.append(con_contorno(capa))
    return cuadros, (2, 2), 5


def doble_flecha(angulo, n=12):
    """Doble flecha de redimensión en la dirección dada (0 = vertical). Las puntas entran y salen."""
    cuadros = []
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        sal = 1.4 * math.sin(i / n * 2 * math.pi)
        d.rectangle(pts([(14.9, 8), (17.1, 24)]), fill=MAGENTA)
        flecha_vertical(capa, (16, 9 - sal), 7, 5, True)
        flecha_vertical(capa, (16, 23 + sal), 7, 5, False)
        capa = capa.rotate(-angulo, resample=Image.BICUBIC, center=(SIZE * SS / 2, SIZE * SS / 2))
        cuadros.append(con_contorno(capa))
    return cuadros, (16, 16), 5


def c_mover():
    """Cuatro flechas de movimiento que se expanden y contraen."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        sal = 1.3 * math.sin(i / n * 2 * math.pi)
        d.rectangle(pts([(15, 7), (17, 25)]), fill=MAGENTA)
        d.rectangle(pts([(7, 15), (25, 17)]), fill=MAGENTA)
        flecha_vertical(capa, (16, 8 - sal), 6, 4.5, True)
        flecha_vertical(capa, (16, 24 + sal), 6, 4.5, False)
        # Las flechas horizontales se obtienen girando una copia de las verticales.
        horiz = lienzo()
        flecha_vertical(horiz, (16, 8 - sal), 6, 4.5, True)
        flecha_vertical(horiz, (16, 24 + sal), 6, 4.5, False)
        horiz = horiz.rotate(90, resample=Image.BICUBIC, center=(SIZE * SS / 2, SIZE * SS / 2))
        capa.alpha_composite(horiz)
        d.ellipse(pts([(14.2, 14.2), (17.8, 17.8)]), fill=BLANCO)
        cuadros.append(con_contorno(capa))
    return cuadros, (16, 16), 5


def c_arriba():
    """Flecha hacia arriba que rebota suavemente."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        dy = 1.8 * math.sin(i / n * 2 * math.pi)
        flecha_vertical(capa, (16, 11 + dy), 9, 7, True, VERDE)
        d.rectangle(pts([(14, 11 + dy), (18, 27 + dy)]), fill=VERDE)
        cuadros.append(con_contorno(capa))
    return cuadros, (16, 3), 5


def c_ubicacion():
    """Marcador de mapa rojo que salta, con su sombra en el suelo."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = lienzo()
        d = ImageDraw.Draw(capa)
        salto = abs(math.sin(i / n * math.pi)) * 3.5
        d.ellipse(pts([(10, 27), (22, 30)]), fill=(0, 0, 0, 110))
        cx, cy = 16, 12 - salto
        d.polygon(pts([(cx - 7.2, cy + 2), (cx + 7.2, cy + 2), (cx, 26 - salto)]), fill=ROJO)
        d.ellipse(pts([(cx - 8, cy - 8), (cx + 8, cy + 8)]), fill=ROJO)
        d.ellipse(pts([(cx - 3.2, cy - 3.2), (cx + 3.2, cy + 3.2)]), fill=BLANCO)
        cuadros.append(con_contorno(capa))
    return cuadros, (16, 26), 4


def c_persona():
    """Puntero dorado con un avatar de jugador que parpadea (alterna de color)."""
    cuadros = []
    n = 12
    for i in range(n):
        capa = puntero_dorado(escala=0.85)
        d = ImageDraw.Draw(capa)
        col = CIAN if (i // 3) % 2 == 0 else VERDE
        d.ellipse(pts([(19, 14), (25.5, 20.5)]), fill=col)
        d.pieslice(pts([(16.5, 20.5), (28, 33)]), 180, 360, fill=col)
        cuadros.append(con_contorno(capa))
    return cuadros, (2, 2), 6


# Nombre del archivo, función generadora y clave del registro de Windows.
CURSORES = [
    ("normal", c_normal, "Arrow"),
    ("ayuda", c_ayuda, "Help"),
    ("segundo-plano", c_segundo_plano, "AppStarting"),
    ("ocupado", c_ocupado, "Wait"),
    ("precision", c_precision, "Crosshair"),
    ("texto", c_texto, "IBeam"),
    ("escritura", c_escritura, "NWPen"),
    ("no-disponible", c_no_disponible, "No"),
    ("redim-vertical", lambda: doble_flecha(0), "SizeNS"),
    ("redim-horizontal", lambda: doble_flecha(90), "SizeWE"),
    ("redim-diagonal-1", lambda: doble_flecha(45), "SizeNWSE"),
    ("redim-diagonal-2", lambda: doble_flecha(-45), "SizeNESW"),
    ("mover", c_mover, "SizeAll"),
    ("arriba", c_arriba, "UpArrow"),
    ("enlace", c_enlace, "Hand"),
    ("ubicacion", c_ubicacion, "Pin"),
    ("persona", c_persona, "Person"),
]


# ---------------------------------------------------------------------------
# Escritura de formatos .cur y .ani
# ---------------------------------------------------------------------------


def a_cur(imagen, punto):
    """Serializa un fotograma RGBA como archivo .cur de 32 bits con su punto activo."""
    w, h = imagen.size
    pixeles = imagen.convert("RGBA")
    filas = []
    for y in range(h - 1, -1, -1):  # el DIB va de abajo hacia arriba
        fila = bytearray()
        for x in range(w):
            r, g, b, a = pixeles.getpixel((x, y))
            fila += bytes((b, g, r, a))
        filas.append(bytes(fila))
    xor = b"".join(filas)
    ancho_mascara = ((w + 31) // 32) * 4
    mascara = bytes(ancho_mascara * h)  # sin máscara: la transparencia viene del canal alfa
    cabecera = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(xor) + len(mascara), 0, 0, 0, 0)
    datos = cabecera + xor + mascara
    directorio = struct.pack("<HHH", 0, 2, 1)
    entrada = struct.pack("<BBBBHHII", w, h, 0, 0, punto[0], punto[1], len(datos), 22)
    return directorio + entrada + datos


def chunk(id4, datos):
    """Crea un bloque RIFF con relleno a longitud par."""
    relleno = b"\x00" if len(datos) % 2 else b""
    return id4 + struct.pack("<I", len(datos)) + datos + relleno


def a_ani(cuadros, punto, jiffies):
    """Empaqueta los fotogramas como un cursor animado .ani (1 jiffy = 1/60 s)."""
    n = len(cuadros)
    anih = struct.pack("<IIIIIIIII", 36, n, n, SIZE, SIZE, 32, 1, jiffies, 1)
    fram = b"fram" + b"".join(chunk(b"icon", a_cur(c, punto)) for c in cuadros)
    cuerpo = b"ACON" + chunk(b"anih", anih) + chunk(b"LIST", fram)
    return b"RIFF" + struct.pack("<I", len(cuerpo)) + cuerpo


def hoja_de_vista_previa(resultados):
    """Genera una hoja PNG con varios fotogramas de cada cursor sobre fondo claro y oscuro."""
    escala, cols = 3, 6
    celda = SIZE * escala + 8
    filas = len(resultados)
    hoja = Image.new("RGBA", (celda * cols * 2, celda * filas), (0, 0, 0, 0))
    for fila, (nombre, cuadros) in enumerate(resultados):
        for lado, fondo in enumerate(((236, 236, 242, 255), (28, 26, 38, 255))):
            bloque = Image.new("RGBA", (celda * cols, celda), fondo)
            for c in range(cols):
                cuadro = cuadros[int(c * len(cuadros) / cols)]
                grande = cuadro.resize((SIZE * escala, SIZE * escala), Image.NEAREST)
                bloque.alpha_composite(grande, (c * celda + 4, 4))
            hoja.paste(bloque, (lado * celda * cols, fila * celda))
    hoja.save(PREVIEW / "hoja.png")


def main():
    SALIDA.mkdir(exist_ok=True)
    PREVIEW.mkdir(exist_ok=True)
    resultados = []
    for nombre, fn, _ in CURSORES:
        cuadros, punto, ritmo = fn()
        (SALIDA / f"{nombre}.ani").write_bytes(a_ani(cuadros, punto, ritmo))
        resultados.append((nombre, cuadros))
        print(f"{nombre}.ani  ({len(cuadros)} fotogramas, punto activo {punto})")
    hoja_de_vista_previa(resultados)


if __name__ == "__main__":
    main()
