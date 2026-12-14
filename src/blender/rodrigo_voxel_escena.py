# =============================================================================
#  Rodrigo · escena voxel isométrica para Blender (bpy)
# -----------------------------------------------------------------------------
#  Ejecutar en Blender 4.2+ / 5.x (Scripting o el MCP de Blender):
#      exec(open(r"...\src\blender\rodrigo_voxel_escena.py", encoding="utf-8").read())
#
#  Metodología: todo se construye sobre una cuadrícula de vóxeles (estilo
#  Blockbench). Cada pieza es un diccionario {(x, y, z): (color, material)};
#  al final se convierte en mallas que solo tienen las caras visibles, con
#  color por vértice y una oclusión ambiental suave horneada en las esquinas.
#
#  Ejes: X derecha, Y hacia atrás, Z arriba. El personaje mira hacia -Y.
#  1 vóxel = VOX metros.
#
#  Jerarquía resultante:
#      Escena_Rodrigo (Empty)
#      ├── Isla
#      ├── Personaje (Empty)  → Zapatillas, Pantalon, Camisa, Brazos, Manos,
#      │                         Cabeza, Cara, Pelo, Gafas, Reloj, Pulseras
#      ├── Entorno (Empty)    → Arboles, Caja, Laptop, Servidor, Mochila,
#      │                         Cerca, Flores
#      └── Flotantes (Empty)  → Nubes, Corazon, Wifi
# =============================================================================
import math

VOX = 0.02                      # tamaño del vóxel en metros
ROT_PERSONAJE = math.radians(28)  # gira al personaje hacia la cámara
EXPORT_GLB = None               # ruta .glb o None
RENDER_PNG = None               # ruta .png o None

# ----------------------------------------------------------------- paleta ----
PAL = {
    "piel": "#f2c49c", "piel_sombra": "#e0a780", "piel_oreja": "#d99a74",
    "rubor": "#f3a196", "ojo_oscuro": "#24150e", "ojo": "#3d2618", "ojo_claro": "#73482b",
    "boca_borde": "#6b1e1a", "boca_dentro": "#3a0f0e", "lengua": "#e0625a", "dientes": "#fbf8f2",
    "pelo": "#231914", "pelo_2": "#2e221c", "pelo_3": "#17100d",
    "camisa": "#5b3a26", "camisa_osc": "#46291a", "camisa_borde": "#6e4a33", "boton": "#c4a688",
    "puño": "#8a6a52",
    "pantalon": "#353c4b", "pantalon_osc": "#2b3140", "pantalon_puño": "#4a5264",
    "zap": "#f6f6f3", "zap_suela": "#d7d9de", "zap_det": "#e3e5ea",
    "gafa": "#111216", "gafa_brillo": "#6b6e76",
    "reloj_correa": "#c99a45", "reloj_caja": "#9aa0aa", "reloj_pantalla": "#2fd0ff",
    "puls_rojo": "#d33a32", "puls_blanco": "#f4f2ec", "puls_amarillo": "#f0c23a",
    "pasto": ["#5fae3a", "#6cbd43", "#4f9a31", "#79c94d", "#58a536"],
    "tierra": ["#8a5a34", "#7a4e2c", "#6b4426", "#946238"], "piedra": "#a59f94",
    "tronco": "#6b4a2b", "tronco_osc": "#563a21", "hoja": "#4f9a31", "hoja_claro": "#6cbd43",
    "madera": "#a4733f", "madera_osc": "#6e4726",
    "metal": "#9298a2", "metal_osc": "#23272e", "led_cian": "#5fd7f7", "led_ambar": "#f3c73a",
    "laptop": "#a3a8b0", "teclas": "#3a3f48", "pantalla": "#4fb6ee",
    "mochila": "#9b7a4a", "mochila_osc": "#7a5c34", "correa": "#3a3f48", "hebilla": "#e09a3a",
    "cerca": "#8a5f36", "cerca_claro": "#a2723f",
    "nube": "#f4f6f9", "nube_sombra": "#e6eaf0", "corazon": "#e0383f", "corazon_claro": "#ff6b6b",
    "corazon_osc": "#b8262e", "wifi": "#3aa0e6",
}

# ------------------------------------------------------- utilidades vóxel ----
def _h(*a):
    """Hash determinista 0..1 (misma escena en cada ejecución)."""
    h = 2166136261
    for v in a:
        h = ((h ^ (int(v) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
    return h / 0xFFFFFFFF


def _rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


class Pieza:
    """Conjunto de vóxeles de una pieza (un objeto final de Blender)."""

    def __init__(self, nombre, padre):
        self.nombre, self.padre, self.v = nombre, padre, {}

    def put(self, x, y, z, color, mat="M_Voxel_Mate", var=0.06):
        if isinstance(color, (list, tuple)) and isinstance(color[0], str):
            color = color[int(_h(x, y, z, 7) * len(color)) % len(color)]
        r = (_h(x, y, z, 1) - 0.5) * 2 * var
        rgb = tuple(max(0, min(255, int(c * (1 + r)))) for c in _rgb(color))
        self.v[(x, y, z)] = (rgb, mat)

    def box(self, x0, x1, y0, y1, z0, z1, color, mat="M_Voxel_Mate", var=0.06):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.put(x, y, z, color, mat, var)

    def rm(self, x, y, z):
        self.v.pop((x, y, z), None)

    def has(self, x, y, z):
        return (x, y, z) in self.v


PIEZAS = {}


def pieza(nombre, padre):
    if nombre not in PIEZAS:
        PIEZAS[nombre] = Pieza(nombre, padre)
    return PIEZAS[nombre]


# =============================================================================
#  ISLA
# =============================================================================
ISLA = 36  # semilado en vóxeles (isla de 72 x 72)


def crear_isla():
    p = pieza("Isla", "Escena_Rodrigo")
    for x in range(-ISLA, ISLA):
        for y in range(-ISLA, ISLA):
            borde = x in (-ISLA, ISLA - 1) or y in (-ISLA, ISLA - 1)
            gota = 1 + (_h(x, y, 3) > 0.45) + (_h(x, y, 4) > 0.8)  # pasto que cae por el borde
            p.put(x, y, -1, PAL["pasto"], var=0.05)
            for z in range(-16, -1):
                ins = 0 if z > -12 else (5 if z > -15 else 10)
                if x < -ISLA + ins or x > ISLA - 1 - ins or y < -ISLA + ins or y > ISLA - 1 - ins:
                    continue
                if borde and z >= -1 - gota:
                    p.put(x, y, z, PAL["pasto"], var=0.05)
                elif _h(x, y, z, 9) > 0.965:
                    p.put(x, y, z, PAL["piedra"], var=0.04)
                else:
                    p.put(x, y, z, PAL["tierra"], var=0.05)
    # Mechones de pasto
    for i in range(70):
        x, y = int(_h(i, 1) * 68) - 34, int(_h(i, 2) * 68) - 34
        if -12 < x < 10 and -14 < y < 8:
            continue
        p.put(x, y, 0, "#4f9a31"); p.put(x, y, 1, "#6cbd43")
        if _h(i, 3) > 0.5:
            p.put(x + 1, y, 0, "#58a536")
        if _h(i, 4) > 0.6:
            p.put(x, y + 1, 0, "#58a536"); p.put(x, y + 1, 1, "#79c94d"); p.put(x, y + 1, 2, "#79c94d")


# =============================================================================
#  PERSONAJE
# =============================================================================
def crear_zapatillas():
    p = pieza("Zapatillas", "Personaje")
    for lado in (-1, 1):
        x0, x1 = (1, 9) if lado > 0 else (-9, -1)
        p.box(x0, x1, -7, 3, 0, 0, PAL["zap_suela"], var=0.02)         # suela
        p.box(x0, x1, -7, 3, 1, 3, PAL["zap"], var=0.02)               # capellada
        p.box(x0, x1, -7, -6, 3, 3, PAL["zap"], var=0.02)
        for x in range(x0, x1 + 1):                                    # puntera redondeada
            p.rm(x, -7, 3)
        p.box(x0, x1, -7, -7, 1, 1, PAL["zap_det"], var=0.02)         # franja
        cx = (x0 + x1) // 2
        for y in (-5, -4, -3):                                         # cordones
            p.put(cx, y, 4, PAL["zap_det"], var=0.0)
            p.put(cx - 1, y, 4, PAL["zap"], var=0.0); p.put(cx + 1, y, 4, PAL["zap"], var=0.0)


def crear_pantalon():
    p = pieza("Pantalon", "Personaje")
    for lado in (-1, 1):
        x0, x1 = (1, 8) if lado > 0 else (-8, -1)
        p.box(x0 - (1 if lado < 0 else 0), x1 + (1 if lado > 0 else 0), -5, 4, 4, 5, PAL["pantalon_puño"], var=0.04)
        p.box(x0, x1, -4, 3, 6, 21, PAL["pantalon"], var=0.05)
        for z in range(7, 21):                                         # pliegues
            if _h(lado, z, 5) > 0.72:
                p.put(x0 + int(_h(z, lado) * 7), -4, z, PAL["pantalon_osc"], var=0.02)
    p.box(-1, 1, -4, 3, 14, 21, PAL["pantalon"], var=0.05)           # entrepierna


def crear_camisa():
    p = pieza("Camisa", "Personaje")
    p.box(-10, 10, -5, 4, 19, 38, PAL["camisa"], var=0.06)
    p.box(-10, 10, -5, 4, 19, 19, PAL["camisa_osc"], var=0.04)       # dobladillo
    for z in range(20, 37):                                           # tapeta
        p.put(0, -6, z, PAL["camisa_osc"], var=0.03)
    for z in (22, 26, 30, 34):                                        # botones
        p.put(0, -7, z, PAL["boton"], var=0.02)
    for x in range(3, 8):                                             # bolsillo (izq. del personaje)
        p.put(x, -6, 33, PAL["camisa_osc"])
        p.put(x, -6, 28, PAL["camisa_osc"])
    for z in range(28, 34):
        p.put(3, -6, z, PAL["camisa_osc"]); p.put(7, -6, z, PAL["camisa_osc"])
    # Cuello abierto en V y solapas
    for z, w in ((38, 2), (37, 1), (36, 0)):
        for x in range(-w, w + 1):
            p.rm(x, -5, z)
    for lado in (-1, 1):
        for i, z in enumerate((39, 38, 37, 36)):
            for x in range(1 + i, 6):
                p.put(lado * x, -6, z, PAL["camisa_borde"] if x == 1 + i else PAL["camisa_osc"])
    p.box(-7, 7, -5, 5, 39, 39, PAL["camisa_osc"])                    # cuello por detrás


def crear_brazos():
    """Brazos doblados con las manos a la altura de los hombros (seña de rock)."""
    b = pieza("Brazos", "Personaje")
    m = pieza("Manos", "Personaje")
    for lado in (-1, 1):
        xs = lambda a, c: (a, c) if lado > 0 else (-c, -a)
        b.box(*xs(11, 15), -3, 2, 30, 38, PAL["camisa"], var=0.06)     # manga
        b.box(*xs(11, 16), -4, 3, 28, 30, PAL["puño"], var=0.05)       # manga arremangada
        m.box(*xs(12, 15), -4, 0, 23, 27, PAL["piel"], var=0.03)       # brazo hasta el codo
        for i in range(8):                                             # antebrazo hacia delante y arriba
            y, z = -4 - (i * 2) // 3, 24 + i
            m.box(*xs(12 + i // 3, 15 + i // 3), y - 2, y, z, z + 1, PAL["piel"], var=0.03)
        # Mano: palma hacia el espectador; índice y meñique arriba (cuernos)
        m.box(*xs(13, 18), -13, -10, 32, 37, PAL["piel"], var=0.03)
        m.box(*xs(13, 14), -12, -11, 38, 44, PAL["piel"], var=0.03)   # índice
        m.box(*xs(17, 18), -12, -11, 38, 43, PAL["piel"], var=0.03)   # meñique
        m.box(*xs(15, 16), -14, -14, 35, 37, PAL["piel_sombra"], var=0.02)  # medio y anular doblados
        m.box(*xs(14, 16), -14, -14, 34, 34, PAL["piel"], var=0.02)   # pulgar cruzado
        m.box(*xs(14, 16), -13, -12, 38, 38, PAL["piel_sombra"], var=0.02)  # nudillos
    # Reloj inteligente (muñeca a la izquierda de la imagen) y pulseras (derecha)
    r = pieza("Reloj", "Personaje")
    r.box(-18, -12, -11, -7, 30, 31, PAL["reloj_correa"], var=0.03)
    r.box(-17, -13, -12, -12, 29, 32, PAL["reloj_caja"], var=0.02)
    r.box(-16, -14, -13, -13, 30, 31, PAL["reloj_pantalla"], mat="M_Emision_Reloj", var=0.0)
    pu = pieza("Pulseras", "Personaje")
    for i, c in enumerate(("puls_blanco", "puls_rojo", "puls_amarillo")):
        pu.box(12, 18, -11, -7, 30 - i, 30 - i, PAL[c], var=0.02)


def crear_cabeza():
    c = pieza("Cabeza", "Personaje")
    c.box(-3, 3, -3, 2, 39, 40, PAL["piel"], var=0.03)                # cuello
    c.box(-11, 11, -11, 9, 40, 59, PAL["piel"], var=0.03)
    for x in (-11, 11):                                               # mandíbula redondeada
        for y in range(-11, 10):
            c.rm(x, y, 40)
    for x in range(-11, 12):
        if abs(x) >= 8:
            c.rm(x, -11, 40)
    for lado in (-12, 12):                                            # orejas
        c.box(lado, lado, -3, 1, 46, 51, PAL["piel"], var=0.02)
        c.box(lado, lado, -2, 0, 47, 50, PAL["piel_oreja"], var=0.02)


def crear_cara():
    """Rasgos pintados sobre el plano frontal (y = -11) y una nariz que sobresale."""
    f = pieza("Cara", "Personaje")
    Y = -12  # una capa delante del rostro para que el color quede limpio

    def px(x, z, col, var=0.0):
        f.put(x, Y, z, PAL[col] if col in PAL else col, var=var)

    for lado in (-1, 1):
        xo = (lambda a: -a) if lado < 0 else (lambda a: a)
        # Cejas gruesas, un poco inclinadas
        for a in range(3, 8):
            px(xo(a), 55, "pelo")
        px(xo(8), 54, "pelo"); px(xo(3), 56, "pelo")
        # Ojo 5x6: pestaña, iris oscuro, iris claro abajo y brillo
        for a in range(4, 9):
            px(xo(a), 52, "ojo_oscuro")
            for z in (49, 50, 51):
                px(xo(a), z, "ojo")
            for z in (47, 48):
                px(xo(a), z, "ojo_claro")
        bx = -8 if lado < 0 else 4                                    # brillo siempre a la izquierda
        px(bx + 1, 51, "#ffffff"); px(bx + 2, 51, "#ffffff"); px(bx + 1, 50, "#ffffff")
        px(bx + 3, 48, "#ffffff")
        # Rubor
        for a in (8, 9, 10):
            px(xo(a), 45, "rubor"); px(xo(a), 46, "rubor")
    # Nariz
    f.put(0, Y - 1, 46, PAL["piel"], var=0.0); f.put(0, Y - 1, 45, PAL["piel_sombra"], var=0.0)
    px(-1, 44, "piel_sombra"); px(1, 44, "piel_sombra")
    # Boca abierta y sonriente
    for x in range(-4, 5):
        px(x, 43, "dientes" if abs(x) <= 3 else "boca_borde")
        px(x, 42, "boca_dentro" if abs(x) <= 3 else "boca_borde")
    for x in range(-3, 4):
        px(x, 41, "lengua" if abs(x) <= 2 else "boca_borde")
    for x in range(-2, 3):
        px(x, 40, "boca_borde")
    px(-4, 44, "boca_borde"); px(4, 44, "boca_borde")


def crear_pelo():
    """Volumen de pelo en bloques: elipsoide + mechones, con flequillo dentado."""
    p = pieza("Pelo", "Personaje")
    cab = PIEZAS["Cabeza"]
    mechones = []
    for i in range(46):
        th, ph = _h(i, 21) * 2 * math.pi, 0.25 + _h(i, 22) * 1.2
        mechones.append((15.6 * math.cos(th) * math.sin(ph), -0.5 + 14.2 * math.sin(th) * math.sin(ph),
                         55 + 13.5 * math.cos(ph), 2.6 + _h(i, 23) * 2.4))

    def flequillo(x):  # altura inferior del flequillo según la columna (dentado)
        return 57 + int(_h(x // 2, 5) * 2) + (1 if abs(x) > 8 else 0)

    for x in range(-19, 20):
        for y in range(-16, 16):
            for z in range(42, 72):
                nx, ny, nz = x / 15.4, (y + 0.5) / 14.0, (z - 55.5) / 14.0
                dentro = nx * nx + ny * ny + nz * nz <= 1 + (_h(x // 2, y // 2, z // 2, 12) - 0.5) * 0.22
                if not dentro:
                    dentro = any((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 <= r * r for a, b, c, r in mechones)
                if not dentro or cab.has(x, y, z):
                    continue
                if y <= -9 and abs(x) <= 11 and z < flequillo(x):      # ventana de la cara
                    continue
                if abs(x) >= 11 and y < 2 and z < 52 + (y < -6):       # sienes y orejas libres
                    continue
                if y < 6 and z < 52:                                   # no bajar delante de la cara
                    continue
                if z < 44:
                    continue
                tono = "pelo" if _h(x, y, z, 2) > 0.35 else ("pelo_2" if _h(x, y, z, 3) > 0.4 else "pelo_3")
                p.put(x, y, z, PAL[tono], var=0.08)
    # Mechones que caen sobre la frente (en grupos de 2)
    for x, largo in ((-10, 2), (-6, 1), (-2, 2), (1, 1), (5, 2), (9, 1)):
        b = flequillo(x)
        for k in range(1, largo + 1):
            for dx in (0, 1):
                p.put(x + dx, -12, b - k, PAL["pelo"], var=0.06)
                p.put(x + dx, -11, b - k, PAL["pelo"], var=0.06)
    # Patillas delante de las orejas
    for lado in (-1, 1):
        p.box(lado * 12, lado * 13, -8, -4, 49, 54, PAL["pelo"], var=0.06)
    # Antenas de pelo en la coronilla
    def tope(x, y):
        zs = [z for (a, b, z) in p.v if a == x and b == y]
        return max(zs) if zs else 68
    for x, y, h in ((-1, -1, 3), (3, 1, 2), (-4, 2, 2)):
        t = tope(x, y)
        p.box(x, x, y, y, t + 1, t + h, PAL["pelo"], var=0.04)
        p.put(x + 1, y, t + h, PAL["pelo"], var=0.04)


def crear_gafas():
    """Gafas de sol apoyadas sobre el pelo, con brillos diagonales y patillas."""
    g = pieza("Gafas", "Personaje")
    pelo = PIEZAS["Pelo"]

    def tope(x, y):
        zs = [z for (a, b, z) in pelo.v if a == x and b == y]
        return max(zs) if zs else 60

    base = max(tope(x, y) for x in range(-10, 11) for y in range(-11, -6)) - 1
    for lado in (-1, 1):
        x0 = 2 if lado > 0 else -11
        for x in range(x0, x0 + 10):
            for i, y in enumerate(range(-12, -6)):
                z = base + i // 2                                      # inclinadas hacia atrás
                marco = x in (x0, x0 + 9) or i in (0, 5)
                brillo = (x - x0) - i in (3, 4, 7)
                col = PAL["gafa"] if marco else (PAL["gafa_brillo"] if brillo else "#1b1c21")
                g.put(x, y, z, col, var=0.02)
        # Patilla hacia atrás por el costado del pelo
        for y in range(-7, 5):
            xs = [a for (a, b, z) in pelo.v if b == y and z == base + 1 and a * lado > 0]
            if xs:
                g.put((max(xs) + 1) if lado > 0 else (min(xs) - 1), y, base + 1, PAL["gafa"], var=0.0)
    g.box(-1, 1, -10, -9, base, base, PAL["gafa"], var=0.0)            # puente


def crear_personaje():
    crear_zapatillas()
    crear_pantalon()
    crear_camisa()
    crear_brazos()
    crear_cabeza()
    crear_cara()
    crear_pelo()
    crear_gafas()


# =============================================================================
#  ENTORNO
# =============================================================================
def crear_arbol(nombre, cx, cy, alto, r):
    p = pieza(nombre, "Entorno")
    p.box(cx - 1, cx + 2, cy - 1, cy + 2, 0, alto, PAL["tronco"], var=0.08)
    for z in range(0, alto, 3):                                        # vetas
        p.put(cx - 1, cy - 1, z, PAL["tronco_osc"], var=0.02)
    p.box(cx - 4, cx - 2, cy, cy + 1, alto - 6, alto - 5, PAL["tronco"])   # rama
    p.box(cx + 3, cx + 5, cy, cy + 1, alto - 4, alto - 3, PAL["tronco"])
    copas = [(0, 0, 0, r), (-r, -1, -3, r - 2), (r, 1, -2, r - 2), (0, -r + 2, 3, r - 2), (1, 1, r - 1, r - 2), (-2, r - 2, 1, r - 2)]
    for ox, oy, oz, s in copas:
        p.box(cx + ox - s, cx + ox + s, cy + oy - s, cy + oy + s, alto + oz, alto + oz + s + 1, PAL["hoja"], var=0.12)
    for x in range(cx - 2 * r, cx + 2 * r + 1):                       # cara superior más clara
        for y in range(cy - 2 * r, cy + 2 * r + 1):
            for z in range(alto + 2 * r + 4, alto - 6, -1):
                if p.has(x, y, z):
                    p.put(x, y, z, PAL["hoja_claro"] if _h(x, y) > 0.45 else "#5fae3a", var=0.1)
                    break


def crear_caja_laptop():
    c = pieza("Caja", "Entorno")
    X0, X1, Y0, Y1, Z1 = -31, -19, -27, -15, 11
    c.box(X0, X1, Y0, Y1, 0, Z1, PAL["madera"], var=0.06)
    for x in range(X0, X1 + 1):                                        # cara frontal: marco + diagonal
        for z in range(0, Z1 + 1):
            if x in (X0, X1) or z in (0, Z1) or (x - X0) == z or (x - X0) == z + 1 or z in (4, 8):
                c.put(x, Y0, z, PAL["madera_osc"], var=0.05)
    for y in range(Y0, Y1 + 1):                                        # cara lateral
        for z in range(0, Z1 + 1):
            if y in (Y0, Y1) or z in (0, Z1) or (y - Y0) == z:
                c.put(X0, y, z, PAL["madera_osc"], var=0.05)
    for x in range(X0, X1 + 1):                                        # cara superior: tablones
        c.put(x, Y0 + 4, Z1, PAL["madera_osc"], var=0.05); c.put(x, Y0 + 8, Z1, PAL["madera_osc"], var=0.05)
    l = pieza("Laptop", "Entorno")
    l.box(-29, -21, -25, -18, 12, 12, PAL["laptop"], var=0.02)       # base
    for x in range(-28, -21):
        for y in range(-24, -20):
            if (x + y) % 2 == 0:
                l.put(x, y, 12, PAL["teclas"], var=0.03)
    for i, z in enumerate(range(13, 22)):                              # tapa inclinada
        y = -18 + (i // 4)
        l.box(-29, -21, y, y, z, z, PAL["laptop"], var=0.02)
    for i, z in enumerate(range(14, 21)):                              # pantalla con "código"
        y = -19 + (i // 4) if i // 4 == 0 else -19 + (i // 4)
        for x in range(-28, -21):
            col, mat = PAL["pantalla"], "M_Emision_Pantalla"
            fila = (z - 14)
            largo = (3, 5, 2, 6, 4, 3, 5)[fila]
            sang = (0, 1, 1, 2, 1, 0, 1)[fila]
            if fila % 1 == 0 and -28 + sang <= x < -28 + sang + largo and fila not in (6,):
                col = ("#ffffff", "#c6f1ff", "#ffe27a", "#ffffff", "#9ff0c8", "#ffffff", "#ffffff")[fila]
            l.put(x, y - 1, z, col, mat=mat, var=0.0)


def crear_servidor():
    s = pieza("Servidor", "Entorno")
    X0, X1, Y0, Y1, Z1 = 14, 24, 3, 13, 11
    s.box(X0, X1, Y0, Y1, 0, Z1, PAL["metal"], var=0.03)
    for x in range(X0 + 1, X1):                                        # panel frontal
        for z in range(1, Z1):
            s.put(x, Y0, z, PAL["metal_osc"], var=0.04)
    for z in (3, 6, 9):
        for x in range(X0 + 2, X0 + 6):
            if x % 2 == 0:
                s.put(x, Y0 - 1, z, PAL["led_ambar"], mat="M_Emision_LED_Ambar", var=0.0)
        for x in range(X0 + 6, X1 - 1):
            if x % 2 == 1:
                s.put(x, Y0 - 1, z, PAL["led_cian"], mat="M_Emision_LED_Cian", var=0.0)
    for y in range(Y0 + 1, Y1):                                        # lateral con ranuras
        for z in range(1, Z1):
            s.put(X1, y, z, PAL["metal_osc"] if y % 3 else PAL["led_cian"],
                  mat="M_Voxel_Mate" if y % 3 else "M_Emision_LED_Cian", var=0.03)
    for x in range(X0 + 3, X1 - 2):                                    # tapa con luz
        for y in range(Y0 + 3, Y1 - 2):
            s.put(x, y, Z1, PAL["led_cian"], mat="M_Emision_LED_Cian", var=0.0)
    for x in (X0, X1):                                                 # esquinas brillantes
        for y in (Y0, Y1):
            for z in (0, Z1):
                s.put(x, y, z, "#8feaff", mat="M_Emision_LED_Cian", var=0.0)


def crear_mochila():
    m = pieza("Mochila", "Entorno")
    m.box(25, 31, -7, -2, 0, 8, PAL["mochila"], var=0.06)
    m.box(25, 31, -7, -2, 9, 9, PAL["mochila_osc"])
    m.box(25, 31, -8, -8, 5, 9, PAL["mochila_osc"])                  # solapa
    m.box(26, 30, -8, -8, 1, 3, PAL["mochila_osc"])                  # bolsillo
    m.put(28, -9, 6, PAL["hebilla"], var=0.0)
    m.box(32, 32, -5, -3, 2, 8, PAL["correa"], var=0.03)             # correa lateral
    m.box(27, 29, -4, -4, 10, 11, PAL["correa"], var=0.02)           # asa


def crear_cerca():
    c = pieza("Cerca", "Entorno")
    for y in (0, 11, 22):
        c.box(32, 33, y, y + 1, 0, 13, PAL["cerca"], var=0.06)
    for z in (4, 9):
        c.box(32, 32, 0, 23, z, z + 1, PAL["cerca_claro"], var=0.06)


def crear_flores():
    f = pieza("Flores", "Entorno")
    for x, y, petalo in ((-33, -30, "#f4f4f0"), (-32, -12, "#f4f4f0"), (-25, -33, "#f4f4f0"), (-16, -24, "#f4f4f0"),
                         (-14, -9, "#f2a8c8"), (-21, -7, "#f4f4f0"), (-8, -30, "#f4f4f0")):
        f.box(x, x, y, y, 0, 3, "#3f8a2a", var=0.05)
        f.put(x + 1, y, 1, "#4f9a31")
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            f.put(x + dx, y + dy, 4, petalo, var=0.02)
        f.put(x, y, 4, "#f2c230", var=0.02)


def crear_entorno():
    crear_arbol("Arbol_Izquierdo", -32, -12, 21, 5)
    crear_arbol("Arbol_Derecho", 24, 25, 15, 5)
    crear_caja_laptop()
    crear_servidor()
    crear_mochila()
    crear_cerca()
    crear_flores()


# =============================================================================
#  ELEMENTOS FLOTANTES
# =============================================================================
def crear_flotantes():
    n = pieza("Nubes", "Flotantes")

    def nube(cx, cy, cz, s):
        n.box(cx - 3 * s, cx + 3 * s, cy - s, cy + s, cz, cz + s, PAL["nube_sombra"], mat="M_Nube", var=0.02)
        n.box(cx - 2 * s, cx + s, cy - s, cy + s, cz + s + 1, cz + 2 * s, PAL["nube"], mat="M_Nube", var=0.02)
        n.box(cx + s, cx + 2 * s, cy - s, cy + s, cz + s, cz + s + max(1, s // 2), PAL["nube"], mat="M_Nube", var=0.02)

    nube(-44, 6, 66, 3)
    nube(-36, -10, 55, 2)
    nube(42, 6, 70, 3)
    h = pieza("Corazon", "Flotantes")
    for r, fila in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for c, ch in enumerate(fila):
            if ch == "1":
                col = PAL["corazon_claro"] if (r == 1 and c in (1, 2)) else PAL["corazon"]
                h.put(28 + c, -14, 70 - r, col, var=0.03)
                h.put(28 + c, -13, 70 - r, PAL["corazon_osc"], var=0.03)
    w = pieza("Wifi", "Flotantes")
    for r, fila in enumerate(("0011111100", "0100000010", "1001111001", "0010000100", "0000110000", "0000110000")):
        for c, ch in enumerate(fila):
            if ch == "1":
                w.put(27 + c, -14, 59 - r, PAL["wifi"], mat="M_Emision_Wifi", var=0.0)


# =============================================================================
#  VÓXELES → MALLAS (solo caras visibles + oclusión ambiental por vértice)
# =============================================================================
CARAS = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
         ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
         ((0, 1, 0), [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]),
         ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
         ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
         ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)])]
AO = (1.0, 0.86, 0.74, 0.62)
SUELTAS = {"Nubes", "Corazon", "Wifi"}  # no se ocultan caras contra otras piezas


def caras_visibles():
    """{pieza: {material: [(verts4, colores4)]}}."""
    ocup = {}
    for p in PIEZAS.values():
        for k in p.v:
            ocup[k] = p.nombre
    out = {}
    for p in PIEZAS.values():
        suelta = p.nombre in SUELTAS
        for (x, y, z), (col, mat) in p.v.items():
            for n, esquinas in CARAS:
                vec = (x + n[0], y + n[1], z + n[2])
                # Solo se ocultan caras contra piezas del mismo grupo (el personaje
                # gira y salta, así que no tapa caras de la isla).
                if vec in p.v or (not suelta and vec in ocup and PIEZAS[ocup[vec]].padre == p.padre):
                    continue
                ejes = [i for i in range(3) if n[i] == 0]
                vs, cs = [], []
                for e in esquinas:
                    vs.append((x + e[0], y + e[1], z + e[2]))
                    a = list(vec); a[ejes[0]] += 1 if e[ejes[0]] else -1
                    b = list(vec); b[ejes[1]] += 1 if e[ejes[1]] else -1
                    c = list(a); c[ejes[1]] = b[ejes[1]]
                    s1, s2, s3 = tuple(a) in ocup, tuple(b) in ocup, tuple(c) in ocup
                    k = AO[3 if (s1 and s2) else s1 + s2 + s3] if mat in ("M_Voxel_Mate", "M_Nube") else 1.0
                    cs.append(tuple(int(v * k) for v in col))
                out.setdefault(p.nombre, {}).setdefault(mat, []).append((vs, cs))
    return out


def construir_voxeles():
    PIEZAS.clear()
    crear_isla()
    crear_personaje()
    crear_entorno()
    crear_flotantes()
    return caras_visibles()


# =============================================================================
#  BLENDER
# =============================================================================
try:
    import bpy
except ImportError:  # permite probar la parte de vóxeles fuera de Blender
    bpy = None


def configurar_materiales():
    """Materiales mate (rugosidad alta) que leen el color por vértice; emisión
    para pantallas y LEDs."""
    def mat(nombre, emision=None, fuerza=2.0, rug=0.9):
        m = bpy.data.materials.get(nombre) or bpy.data.materials.new(nombre)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        salida = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        col = nt.nodes.new("ShaderNodeVertexColor")
        col.layer_name = "Col"
        nt.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rug
        bsdf.inputs["Metallic"].default_value = 0.0
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.25
        if emision:
            bsdf.inputs["Emission Color"].default_value = (*emision, 1.0)
            bsdf.inputs["Emission Strength"].default_value = fuerza
        nt.links.new(bsdf.outputs["BSDF"], salida.inputs["Surface"])
        return m

    return {
        "M_Voxel_Mate": mat("M_Voxel_Mate"),
        "M_Nube": mat("M_Nube", rug=1.0),
        "M_Emision_Pantalla": mat("M_Emision_Pantalla", (0.22, 0.62, 0.95), 1.6),
        "M_Emision_LED_Cian": mat("M_Emision_LED_Cian", (0.2, 0.78, 0.97), 2.5),
        "M_Emision_LED_Ambar": mat("M_Emision_LED_Ambar", (0.97, 0.7, 0.12), 2.5),
        "M_Emision_Reloj": mat("M_Emision_Reloj", (0.15, 0.7, 1.0), 1.5),
        "M_Emision_Wifi": mat("M_Emision_Wifi", (0.15, 0.55, 0.92), 0.8),
    }


def limpiar_escena():
    raiz = bpy.data.objects.get("Escena_Rodrigo")
    if raiz:
        for o in [raiz] + list(raiz.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    for nombre in ("Key_Light", "Fill_Light", "Rim_Light", "Camara_Iso"):
        o = bpy.data.objects.get(nombre)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):          # objetos de ejemplo de un archivo nuevo
        if o.name in ("Cube", "Light", "Camera"):
            bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)


def coleccion():
    c = bpy.data.collections.get("Rodrigo_Voxel")
    if not c:
        c = bpy.data.collections.new("Rodrigo_Voxel")
        bpy.context.scene.collection.children.link(c)
    return c


def vacio(nombre, padre=None, col=None):
    o = bpy.data.objects.new(nombre, None)
    o.empty_display_type = "PLAIN_AXES"
    o.empty_display_size = 0.2
    (col or coleccion()).objects.link(o)
    if padre:
        o.parent = padre
    return o


def crear_malla(nombre, por_material, mats, padre, col):
    verts, caras, colores, ids = [], [], [], []
    indice = {}
    lista = list(por_material.keys())
    for mi, m in enumerate(lista):
        for vs, cs in por_material[m]:
            f = []
            for v in vs:
                clave = (v, m)
                if clave not in indice:
                    indice[clave] = len(verts)
                    verts.append((v[0] * VOX, v[1] * VOX, v[2] * VOX))
                f.append(indice[clave])
            caras.append(f); colores.append(cs); ids.append(mi)
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(verts, [], caras)
    atributo = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    for fi, poly in enumerate(me.polygons):
        for k, li in enumerate(poly.loop_indices):
            r, g, b = colores[fi][k]
            atributo.data[li].color_srgb = (r / 255, g / 255, b / 255, 1.0)
    for m in lista:
        me.materials.append(mats[m])
    me.polygons.foreach_set("material_index", ids)
    me.update()
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    ob.parent = padre
    return ob


def construir_escena(datos, mats):
    col = coleccion()
    raiz = vacio("Escena_Rodrigo", col=col)
    grupos = {"Escena_Rodrigo": raiz}
    for g in ("Personaje", "Entorno", "Flotantes"):
        grupos[g] = vacio(g, raiz, col)
    # El personaje gira alrededor de sus pies (en el centro de la isla, un poco adelante)
    grupos["Personaje"].location = (-2 * VOX, -6 * VOX, 0)
    grupos["Personaje"].rotation_euler[2] = ROT_PERSONAJE
    for nombre, por_mat in datos.items():
        padre = grupos[PIEZAS[nombre].padre]
        crear_malla(nombre, por_mat, mats, padre, col)
    return raiz


def configurar_luces():
    """Luz principal suave, relleno tenue y contraluz que separa al personaje."""
    def sol(nombre, energia, rot, color, angulo):
        d = bpy.data.lights.new(nombre, "SUN")
        d.energy, d.color, d.angle = energia, color, math.radians(angulo)
        o = bpy.data.objects.new(nombre, d)
        o.rotation_euler = [math.radians(a) for a in rot]
        coleccion().objects.link(o)
        return o

    sol("Key_Light", 3.2, (48, 0, -38), (1.0, 0.96, 0.9), 6)       # desde arriba-izquierda-frente
    sol("Fill_Light", 0.9, (62, 0, 125), (0.85, 0.9, 1.0), 25)     # relleno frío desde la derecha
    sol("Rim_Light", 2.2, (-60, 0, 20), (1.0, 0.92, 0.82), 4)      # contraluz desde atrás


def configurar_camara():
    """Cámara ortográfica isométrica (45° en planta, 35,26° de inclinación)."""
    d = bpy.data.cameras.new("Camara_Iso")
    d.type = "ORTHO"
    d.ortho_scale = 2.95
    cam = bpy.data.objects.new("Camara_Iso", d)
    coleccion().objects.link(cam)
    dist = 12.0
    az, el = math.radians(-45), math.radians(35.264)
    objetivo = (0.0, 0.0, 0.5)
    cam.location = (objetivo[0] + dist * math.cos(el) * math.sin(-az),
                    objetivo[1] - dist * math.cos(el) * math.cos(az),
                    objetivo[2] + dist * math.sin(el))
    cam.rotation_euler = (math.radians(90) - el, 0.0, math.radians(45))
    bpy.context.scene.camera = cam
    return cam


def configurar_render(ancho=1200, alto=1500):
    sc = bpy.context.scene
    motores = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in motores else "BLENDER_EEVEE"
    ee = sc.eevee
    for attr, val in (("taa_render_samples", 64), ("use_raytracing", True), ("use_shadows", True),
                      ("shadow_ray_count", 2), ("shadow_step_count", 8), ("use_gtao", True)):
        if hasattr(ee, attr):
            setattr(ee, attr, val)
    sc.render.resolution_x, sc.render.resolution_y = ancho, alto
    sc.render.film_transparent = False
    # "Standard" respeta los colores de la paleta y el crema exacto del fondo
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    # Fondo crema sólido
    w = sc.world or bpy.data.worlds.new("Mundo_Crema")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.87, 0.82, 0.73, 1.0)   # crema (lineal)
    bg.inputs[1].default_value = 1.0


def exportar_glb(ruta):
    raiz = bpy.data.objects["Escena_Rodrigo"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in [raiz] + list(raiz.children_recursive):
        o.select_set(True)
    bpy.context.view_layer.objects.active = raiz
    bpy.ops.export_scene.gltf(filepath=ruta, use_selection=True, export_format="GLB", export_yup=True,
                              export_apply=True, export_materials="EXPORT", export_vertex_color="MATERIAL",
                              export_normals=True, export_texcoords=False, export_animations=False,
                              export_cameras=False, export_lights=False)


def main():
    datos = construir_voxeles()
    if bpy is None:
        return datos
    limpiar_escena()
    mats = configurar_materiales()
    construir_escena(datos, mats)
    configurar_luces()
    configurar_camara()
    configurar_render()
    total = sum(len(l) for d in datos.values() for l in d.values())
    print(f"Escena creada: {len(datos)} piezas, {total} caras visibles ({total * 2} triángulos)")
    if EXPORT_GLB:
        exportar_glb(EXPORT_GLB)
        print("GLB exportado en", EXPORT_GLB)
    if RENDER_PNG:
        bpy.context.scene.render.filepath = RENDER_PNG
        bpy.ops.render.render(write_still=True)
        print("Render guardado en", RENDER_PNG)
    return datos


if __name__ in ("__main__", "__vox__"):
    main()
