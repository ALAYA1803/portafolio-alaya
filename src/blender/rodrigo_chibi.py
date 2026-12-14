# =============================================================================
#  Rodrigo · Chibi Vinyl Art Toy para Blender (bpy)
# -----------------------------------------------------------------------------
#  Ejecutar en Blender 4.2+ / 5.x (pestaña Scripting o MCP de Blender):
#      ns = {"__name__": "rodrigo_chibi"}
#      exec(open(r"...\src\blender\rodrigo_chibi.py", encoding="utf-8").read(), ns)
#      ns["main"]()                       # solo crea la escena
#      ns["main"](png=r"...png", blend=r"...blend", glb=r"...glb")   # glb ligero para la web
#
#  Figura de colección redondeada: todo se construye con primitivas suaves
#  (esferas UV, cápsulas, tornos, cubos biselados) + Subdivision Surface y
#  bpy.ops.object.shade_smooth(). Cero cubos/vóxeles a la vista, cero aristas.
#  Materiales Principled de vinilo mate (roughness ~0.8), SSS suave en la piel,
#  tela gruesa en la camisa y mezclilla suave en el pantalón. Estudio con
#  3 softboxes (Key arriba-izquierda, Fill tenue, Rim de contra para el pelo),
#  ciclorama con degradado gris/azul y cámara de retrato de 85 mm.
#
#  Unidades: metros (figura de ~1 m). Z arriba. El personaje mira hacia -Y.
#  Su izquierda es +X (derecha de la imagen): ahí van la mano que saluda y
#  las pulseras; el reloj va en la muñeca de la izquierda de la imagen (-X).
#
#  Jerarquía exportable:
#      Escena_Chibi
#      ├── Base            (peana circular)
#      └── Personaje → Piernas, Zapatillas, Torso, Brazos, Reloj, Pulseras,
#                      Cabeza, Cara, Cabello, Gafas
#  Estudio (no se exporta): Ciclorama, Softbox_Key/Fill/Rim, Camara_85mm
# =============================================================================
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

ROT_PERSONAJE = math.radians(0)     # gira la figura sobre la peana
CENTRO_CABEZA = Vector((0.0, 0.0, 0.745))
CRANEO = Vector((0.19, 0.175, 0.215))     # radios de la cabeza (x, y, z)
SUBDIV_VISTA, SUBDIV_RENDER = 1, 2

# ------------------------------------------------------------------ paleta --
COLORES = {
    "Piel": "#f6cdb0", "Piel_Sombra": "#eab196", "Rubor": "#f4a99f",
    "Ojo_Blanco": "#fbfaf8", "Iris": "#5a3422", "Pupila": "#1d110b", "Brillo": "#ffffff",
    "Pestana": "#231915", "Boca": "#6b1e1c", "Lengua": "#e9847a", "Dientes": "#fbf8f2",
    "Pelo": "#2d221e",
    "Camisa": "#7a5542", "Camisa_Borde": "#6c4a39", "Puno": "#9a7c6a", "Boton": "#c3a594",
    "Camiseta": "#a19d98",
    "Pantalon": "#3a3e47",
    "Zapatilla": "#f4f3ef", "Suela": "#e0e0dc", "Cordon": "#e9e8e3",
    "Gafa": "#141417", "Lente": "#0b0b0e",
    "Correa": "#a8733f", "Reloj_Caja": "#2a2c31", "Metal": "#b4b8be",
    "Rojo": "#c8302c", "Amarillo": "#e6b52f", "Blanco": "#f1efe9",
    "Base": "#cdd3db", "Ciclorama": "#d4dae2",
}
MATS = {}


def _lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


# =============================================================================
#  MATERIALES (Principled BSDF)
# =============================================================================
def _poner(b, nombre, valor):
    if nombre in b.inputs:
        b.inputs[nombre].default_value = valor


def material(nombre, color, rug=0.8, sss=0.0, sheen=0.0, coat=0.0, coat_rug=0.2,
             emision=0.0, metal=0.0, especular=0.35, relieve=None):
    """relieve: None | ("tela", fuerza) | ("mezclilla", fuerza)."""
    m = bpy.data.materials.get("M_" + nombre) or bpy.data.materials.new("M_" + nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    col = (*_lin(color), 1)
    _poner(b, "Base Color", col)
    _poner(b, "Roughness", rug)
    _poner(b, "Metallic", metal)
    _poner(b, "Specular IOR Level", especular)
    if sss:                                     # vinilo con algo de luz interna
        _poner(b, "Subsurface Weight", sss)
        _poner(b, "Subsurface Radius", (1.0, 0.45, 0.28))
        _poner(b, "Subsurface Scale", 0.04)
    if sheen:                                   # pelusa de tela
        _poner(b, "Sheen Weight", sheen)
        _poner(b, "Sheen Roughness", 0.6)
    if coat:                                    # barniz brillante (ojos, lentes)
        _poner(b, "Coat Weight", coat)
        _poner(b, "Coat Roughness", coat_rug)
    if emision:
        _poner(b, "Emission Color", col)
        _poner(b, "Emission Strength", emision)
    if relieve:
        tipo, fuerza = relieve
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ruido = nt.nodes.new("ShaderNodeTexNoise")
        nt.links.new(tc.outputs["Object"], ruido.inputs["Vector"])
        ruido.inputs["Scale"].default_value = 180.0 if tipo == "tela" else 260.0
        ruido.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = fuerza
        bump.inputs["Distance"].default_value = 0.002
        if tipo == "mezclilla":                 # sarga diagonal suave + ruido
            onda = nt.nodes.new("ShaderNodeTexWave")
            onda.wave_type, onda.bands_direction = "BANDS", "DIAGONAL"
            onda.inputs["Scale"].default_value = 220.0
            onda.inputs["Distortion"].default_value = 1.5
            nt.links.new(tc.outputs["Object"], onda.inputs["Vector"])
            mezcla = nt.nodes.new("ShaderNodeMath")
            mezcla.operation = "MULTIPLY_ADD"
            nt.links.new(onda.outputs["Fac"], mezcla.inputs[0])
            mezcla.inputs[1].default_value = 0.5
            nt.links.new(ruido.outputs["Fac"], mezcla.inputs[2])
            nt.links.new(mezcla.outputs[0], bump.inputs["Height"])
        else:
            nt.links.new(ruido.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = col
    return m


def configurar_materiales():
    MATS["Piel"] = material("Piel", COLORES["Piel"], rug=0.7, sss=0.18)
    MATS["Piel_Sombra"] = material("Piel_Sombra", COLORES["Piel_Sombra"], rug=0.7, sss=0.18)
    MATS["Rubor"] = material("Rubor", COLORES["Rubor"], rug=0.75, sss=0.15)
    MATS["Pelo"] = material("Pelo", COLORES["Pelo"], rug=0.62, especular=0.5)
    MATS["Camisa"] = material("Camisa", COLORES["Camisa"], rug=0.85, sheen=0.35, relieve=("tela", 0.06))
    MATS["Camisa_Borde"] = material("Camisa_Borde", COLORES["Camisa_Borde"], rug=0.85, sheen=0.35, relieve=("tela", 0.06))
    MATS["Puno"] = material("Puno", COLORES["Puno"], rug=0.85, sheen=0.35, relieve=("tela", 0.06))
    MATS["Pantalon"] = material("Pantalon", COLORES["Pantalon"], rug=0.85, sheen=0.25, relieve=("mezclilla", 0.08))
    MATS["Camiseta"] = material("Camiseta", COLORES["Camiseta"], rug=0.9, sheen=0.3)
    for n in ("Zapatilla", "Suela", "Cordon", "Boton", "Base", "Blanco", "Rojo", "Amarillo", "Correa",
              "Boca", "Lengua", "Dientes", "Ojo_Blanco", "Pestana"):
        MATS[n] = material(n, COLORES[n], rug=0.8 if n not in ("Ojo_Blanco", "Dientes") else 0.45)
    MATS["Iris"] = material("Iris", COLORES["Iris"], rug=0.3, coat=1.0, coat_rug=0.08)
    MATS["Pupila"] = material("Pupila", COLORES["Pupila"], rug=0.3, coat=1.0, coat_rug=0.08)
    MATS["Brillo"] = material("Brillo", COLORES["Brillo"], rug=0.3, emision=1.5)
    MATS["Gafa"] = material("Gafa", COLORES["Gafa"], rug=0.4, coat=0.4)
    MATS["Lente"] = material("Lente", COLORES["Lente"], rug=0.08, coat=1.0, coat_rug=0.03, especular=0.6)
    MATS["Reloj_Caja"] = material("Reloj_Caja", COLORES["Reloj_Caja"], rug=0.45, metal=0.3)
    MATS["Metal"] = material("Metal", COLORES["Metal"], rug=0.35, metal=0.8)
    MATS["Pantalla"] = material("Pantalla", "#7fd6ff", rug=0.2, emision=2.6, coat=1.0)
    MATS["Ciclorama"] = material("Ciclorama", COLORES["Ciclorama"], rug=1.0, especular=0.1)


# =============================================================================
#  PRIMITIVAS SUAVES (bmesh) — cada función devuelve el objeto creado
# =============================================================================
def _coleccion(nombre="Rodrigo_Chibi"):
    c = bpy.data.collections.get(nombre)
    if not c:
        c = bpy.data.collections.new(nombre)
        bpy.context.scene.collection.children.link(c)
    return c


def vacio(nombre, padre=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(nombre, None)
    o.empty_display_size = 0.08
    o.location = loc
    _coleccion().objects.link(o)
    o.parent = padre
    return o


def subdividir(o, vista=SUBDIV_VISTA, render=SUBDIV_RENDER):
    m = o.modifiers.new("Subdivision", "SUBSURF")
    m.levels, m.render_levels = vista, render
    return o


def biselar(o, ancho, seg=3):
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments, m.limit_method = ancho, seg, "NONE"
    return o


def _objeto(nombre, bm, mat, padre, loc=(0, 0, 0), rot=None, coleccion="Rodrigo_Chibi"):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nombre, me)
    _coleccion(coleccion).objects.link(o)
    o.parent = padre
    o.location = loc
    if rot is not None:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = rot
    o.data.materials.append(MATS[mat])
    return o


def orientar(eje_z, eje_y=(0, 1, 0)):
    """Cuaternión cuyo eje local Z apunta a eje_z y cuyo Y se acerca a eje_y."""
    z = Vector(eje_z).normalized()
    y = Vector(eje_y)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()


def esfera(nombre, loc, radios, mat, padre, rot=None, seg=24, anillos=14, sub=1, deformar=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=anillos, radius=1.0)
    for v in bm.verts:
        if deformar:
            v.co = deformar(v.co.copy())
        v.co = Vector((v.co.x * radios[0], v.co.y * radios[1], v.co.z * radios[2]))
    o = _objeto(nombre, bm, mat, padre, loc, rot)
    if sub:
        subdividir(o, 1, sub)
    return o


def caja_suave(nombre, loc, dims, mat, padre, radio=0.02, rot=None, ahusar=1.0, sub=1):
    """Cubo con Bevel + Subdivision (nunca se ve como cubo). ahusar escala la cara superior en X."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0] * (ahusar if v.co.z > 0 else 1.0), v.co.y * dims[1], v.co.z * dims[2]))
    o = _objeto(nombre, bm, mat, padre, loc, rot)
    biselar(o, min(radio, min(dims) * 0.49), 3)
    if sub:
        subdividir(o, 1, sub)
    return o


def capsula(nombre, p1, p2, r, mat, padre, r2=None, seg=20):
    """Cápsula de p1 a p2, radio r en p1 y r2 en p2."""
    p1, p2 = Vector(p1), Vector(p2)
    L = (p2 - p1).length
    r2 = r if r2 is None else r2
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=12, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * r2, v.co.y * r2, v.co.z * r2 + L)) if v.co.z > 0 else v.co * r
    o = _objeto(nombre, bm, mat, padre, p1, orientar(p2 - p1))
    return subdividir(o, 1, 1)


def toro(nombre, loc, R, r, mat, padre, eje=(0, 0, 1), arco=360.0, inicio=0.0, seg=32, seg_tubo=12, aplanar=1.0):
    bm = bmesh.new()
    cerrado = arco >= 360
    pasos = seg if cerrado else seg + 1
    anillos = []
    for i in range(pasos):
        a = math.radians(inicio) + math.radians(arco) * i / seg
        c = Vector((R * math.cos(a), R * math.sin(a), 0))
        n = Vector((math.cos(a), math.sin(a), 0))
        anillos.append([bm.verts.new(c + n * (r * math.cos(b)) + Vector((0, 0, r * aplanar * math.sin(b))))
                        for b in (2 * math.pi * j / seg_tubo for j in range(seg_tubo))])
    for i in range(len(anillos) - (0 if cerrado else 1)):
        a, b = anillos[i], anillos[(i + 1) % len(anillos)]
        for j in range(seg_tubo):
            bm.faces.new((a[j], b[j], b[(j + 1) % seg_tubo], a[(j + 1) % seg_tubo]))
    if not cerrado:
        bm.faces.new(anillos[0][::-1])
        bm.faces.new(anillos[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _objeto(nombre, bm, mat, padre, loc, orientar(eje))
    return subdividir(o, 1, 1)


def torno(nombre, loc, perfil, mat, padre, seg=32, sub=1, coleccion="Rodrigo_Chibi"):
    """Sólido de revolución alrededor de Z. perfil = [(z, radio), ...] de arriba a abajo;
    los extremos se cierran con un vértice central (tapas planas y suaves)."""
    bm = bmesh.new()
    anillos = []
    for z, r in perfil:
        anillos.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z))
                        for i in range(seg)])
    for a, b in zip(anillos, anillos[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    arriba = bm.verts.new((0, 0, perfil[0][0]))
    abajo = bm.verts.new((0, 0, perfil[-1][0]))
    for i in range(seg):
        bm.faces.new((arriba, anillos[0][(i + 1) % seg], anillos[0][i]))
        bm.faces.new((abajo, anillos[-1][i], anillos[-1][(i + 1) % seg]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _objeto(nombre, bm, mat, padre, loc, coleccion=coleccion)
    if sub:
        subdividir(o, 1, sub)
    return o


def gajo(nombre, puntos, r, mat, padre, plano=0.55, punta=0.22, centro=None, anillos=12, lados=10, sub=1):
    """Mechón/gajo grueso: tubo aplanado a lo largo de una curva Bézier cuadrática
    (raíz → control → punta) que adelgaza hasta una punta redondeada. El lado
    plano mira hacia 'centro' para que el mechón se apoye sobre la cabeza."""
    p0, p1, p2 = (Vector(p) for p in puntos)
    C = Vector(centro) if centro is not None else CENTRO_CABEZA
    bm = bmesh.new()
    anillos_v = []
    T = None
    for i in range(anillos + 1):
        t = i / anillos
        P = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2
        T = (2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)).normalized()
        N = P - C
        N = (N - T * N.dot(T)).normalized()
        B = T.cross(N)
        rr = r * (punta + (1 - punta) * (1 - t ** 1.7)) * (0.82 + 0.18 * min(1.0, t * 4))
        anillos_v.append([bm.verts.new(P + B * (math.cos(a) * rr) + N * (math.sin(a) * rr * plano))
                          for a in (2 * math.pi * j / lados for j in range(lados))])
    for a, b in zip(anillos_v, anillos_v[1:]):
        for j in range(lados):
            bm.faces.new((a[j], a[(j + 1) % lados], b[(j + 1) % lados], b[j]))
    T0 = (p1 - p0).normalized()
    raiz = bm.verts.new(p0 - T0 * r * 0.5)
    fin = bm.verts.new(p2 + T * r * punta * 0.8)
    for j in range(lados):
        bm.faces.new((raiz, anillos_v[0][(j + 1) % lados], anillos_v[0][j]))
        bm.faces.new((fin, anillos_v[-1][j], anillos_v[-1][(j + 1) % lados]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _objeto(nombre, bm, mat, padre)
    return subdividir(o, 1, sub)


# =============================================================================
#  BASE CIRCULAR
# =============================================================================
def crear_base(raiz):
    """Peana de vinilo: disco sólido con canto redondeado (perfil de torno)."""
    R, H, b = 0.285, 0.045, 0.014
    perfil = [(0.0, R - b)]
    for k in range(1, 5):                                  # canto superior redondeado
        a = math.pi / 2 * k / 4
        perfil.append((-b + b * math.cos(a), R - b + b * math.sin(a)))
    perfil += [(-H + b, R)]
    for k in range(1, 4):                                  # canto inferior
        a = math.pi / 2 * k / 4
        perfil.append((-H + b - b * math.sin(a), R - b + b * math.cos(a)))
    perfil.append((-H, R - b))
    return torno("Base", (0, 0, 0), perfil, "Base", raiz, seg=64, sub=1)


# =============================================================================
#  PERSONAJE
# =============================================================================
def crear_piernas(p):
    g = vacio("Piernas", p)
    caja_suave("Cadera", (0, 0.0, 0.285), (0.235, 0.15, 0.085), "Pantalon", g, radio=0.035)
    # Perneras ligeramente holgadas con pliegues suaves acumulados abajo
    perfil = [(0.31, 0.058), (0.26, 0.061), (0.21, 0.062), (0.17, 0.063), (0.14, 0.066), (0.125, 0.063),
              (0.11, 0.068), (0.095, 0.065), (0.082, 0.07), (0.072, 0.068), (0.066, 0.064)]
    for s in (-1, 1):
        torno(f"Pernera_{'I' if s > 0 else 'D'}", (s * 0.07, 0.0, 0.0), perfil, "Pantalon", g, seg=28)
    z = vacio("Zapatillas", p)
    for s in (-1, 1):
        giro = orientar((0, 0, 1), (s * math.sin(math.radians(8)), math.cos(math.radians(8)), 0))
        x = s * 0.082
        esfera(f"Zapatilla_{s}", (x, -0.03, 0.03), (0.06, 0.104, 0.064), "Zapatilla", z, rot=giro,
               deformar=lambda v: Vector((v.x, v.y, v.z * 0.3 if v.z < 0 else v.z * (1.0 - 0.35 * max(0.0, -v.y)))))
        esfera(f"Suela_{s}", (x, -0.03, 0.017), (0.064, 0.109, 0.026), "Suela", z, rot=giro,
               deformar=lambda v: Vector((v.x, v.y, v.z * 0.35 if v.z < 0 else v.z)))
        for i, (y, zz) in enumerate(((-0.072, 0.078), (-0.052, 0.084), (-0.032, 0.088))):
            capsula(f"Cordon_{s}_{i}", (x - 0.022 - s * 0.0, y, zz), (x + 0.022, y, zz), 0.0055, "Cordon", z)
    return g


def crear_torso(p):
    t = vacio("Torso", p)
    # Camisa marrón de tela gruesa (ligeramente acampanada abajo)
    caja_suave("Camisa", (0, 0.0, 0.394), (0.264, 0.17, 0.29), "Camisa", t, radio=0.065, ahusar=0.9)
    caja_suave("Tapeta", (0, -0.084, 0.395), (0.03, 0.008, 0.25), "Camisa_Borde", t, radio=0.0035)
    for i, z in enumerate((0.31, 0.36, 0.41, 0.46, 0.505)):
        esfera(f"Boton_{i}", (0, -0.0895, z), (0.0085, 0.0045, 0.0085), "Boton", t, seg=14, anillos=8)
    # Bolsillo en el pecho (izquierda del personaje = derecha de la imagen)
    caja_suave("Bolsillo", (0.062, -0.0855, 0.448), (0.062, 0.006, 0.062), "Camisa_Borde", t, radio=0.0025)
    caja_suave("Bolsillo_Tapa", (0.062, -0.0885, 0.478), (0.066, 0.008, 0.017), "Camisa", t, radio=0.0035)
    # Cuello: camiseta gris en la V, pie de cuello y dos solapas en punta
    esfera("Camiseta_V", (0, -0.064, 0.518), (0.024, 0.01, 0.02), "Camiseta", t)
    capsula("Cuello_Piel", (0, 0.0, 0.48), (0, 0.0, 0.6), 0.046, "Piel", t)
    toro("Pie_Cuello", (0, 0.004, 0.538), 0.07, 0.016, "Camisa_Borde", t, arco=200, inicio=-10, aplanar=1.3)
    for s in (-1, 1):
        gajo(f"Solapa_{s}", ((s * 0.07, 0.03, 0.556), (s * 0.092, -0.055, 0.546), (s * 0.03, -0.094, 0.488)),
             0.04, "Camisa_Borde", t, plano=0.3, punta=0.2, centro=(0, 0, 0.42), anillos=10)
    return t


def _mano_abierta(nombre, W, dir_mano, normal_palma, mat, padre, pulgar_hacia):
    """Mano chibi abierta saludando: palma + 4 dedos en abanico + pulgar."""
    za = Vector(dir_mano).normalized()
    q = orientar(za, normal_palma)
    ya = (Vector(normal_palma) - za * Vector(normal_palma).dot(za)).normalized()
    xa = ya.cross(za)
    if xa.dot(Vector(pulgar_hacia)) > 0:
        xa = -xa                      # +xa = lado del meñique
    H = W + za * 0.036
    caja_suave(f"{nombre}_Palma", H, (0.07, 0.03, 0.062), mat, padre, radio=0.014, rot=q)
    for i, (off, ang, L) in enumerate(((-0.024, -0.26, 0.048), (-0.008, -0.08, 0.054),
                                       (0.009, 0.09, 0.05), (0.025, 0.27, 0.04))):
        base = H + za * 0.024 + xa * off
        d = (za * math.cos(ang) + xa * math.sin(ang)).normalized()
        capsula(f"{nombre}_Dedo_{i}", base, base + d * L, 0.0125, mat, padre, r2=0.0115, seg=14)
    base = H - xa * 0.03 - za * 0.008
    capsula(f"{nombre}_Pulgar", base, base + (-xa * 0.75 + za * 0.66).normalized() * 0.036, 0.0135, mat, padre, r2=0.012, seg=14)
    return H


def _mano_relajada(nombre, W, dir_mano, mat, padre):
    """Mano relajada hacia abajo, palma hacia el cuerpo, dedos algo curvados."""
    za = Vector(dir_mano).normalized()
    hacia_cuerpo = Vector((1, 0, 0)) if W.x < 0 else Vector((-1, 0, 0))
    q = orientar(za, hacia_cuerpo)
    ya = (hacia_cuerpo - za * hacia_cuerpo.dot(za)).normalized()
    xa = ya.cross(za)
    if xa.y > 0:
        xa = -xa                      # +xa = hacia delante (lado del pulgar)
    H = W + za * 0.032
    caja_suave(f"{nombre}_Palma", H, (0.062, 0.03, 0.056), mat, padre, radio=0.013, rot=q)
    # dedos juntos en un solo bloque suave, algo curvados hacia la palma
    zd = (za * math.cos(math.radians(22)) + ya * math.sin(math.radians(22))).normalized()
    caja_suave(f"{nombre}_Dedos", H + za * 0.042 + ya * 0.006, (0.058, 0.026, 0.042), mat, padre, radio=0.012,
               rot=orientar(zd, ya))
    base = H + xa * 0.026 + ya * 0.004
    capsula(f"{nombre}_Pulgar", base, base + (za * 0.6 + xa * 0.45 + ya * 0.5).normalized() * 0.034,
            0.0135, mat, padre, r2=0.0125, seg=14)
    return H


def crear_brazos(p):
    """Brazo izquierdo (+X) levantado saludando; brazo derecho (-X) relajado."""
    b = vacio("Brazos", p)
    # --- brazo relajado (izquierda de la imagen) -------------------------------
    S, E, W = Vector((-0.118, 0.0, 0.497)), Vector((-0.168, 0.004, 0.398)), Vector((-0.19, -0.008, 0.315))
    C = S.lerp(E, 0.9)
    capsula("Manga_D", S + Vector((0.02, 0, 0.012)), C, 0.058, "Camisa", b, r2=0.053)
    toro("Remango_D", C, 0.05, 0.02, "Puno", b, eje=E - S, aplanar=1.25)
    esfera("Codo_D", E, (0.033, 0.033, 0.033), "Piel", b, seg=16, anillos=10)
    capsula("Antebrazo_D", E, W, 0.034, "Piel", b, r2=0.03)
    _mano_relajada("Mano_D", W, W - E, "Piel", b)
    # Reloj inteligente con pantalla encendida
    r = vacio("Reloj", p)
    eje = (W - E).normalized()
    fuera = Vector((-0.86, -0.5, 0.0))
    fuera = (fuera - eje * fuera.dot(eje)).normalized()
    Wr = W - eje * 0.012
    toro("Reloj_Correa", Wr, 0.031, 0.0085, "Correa", r, eje=eje, aplanar=1.6, seg_tubo=10)
    caja_suave("Reloj_Caja", Wr + fuera * 0.031, (0.036, 0.03, 0.013), "Reloj_Caja", r, radio=0.006,
               rot=orientar(fuera, eje), sub=1)
    caja_suave("Reloj_Pantalla", Wr + fuera * 0.0385, (0.028, 0.022, 0.003), "Pantalla", r, radio=0.0035,
               rot=orientar(fuera, eje), sub=1)
    # --- brazo que saluda (derecha de la imagen) ------------------------------
    S2, E2, W2 = Vector((0.118, 0.0, 0.497)), Vector((0.212, 0.006, 0.508)), Vector((0.252, -0.012, 0.592))
    C2 = S2.lerp(E2, 0.86)
    capsula("Manga_I", S2 + Vector((-0.02, 0, 0.0)), C2, 0.058, "Camisa", b, r2=0.053)
    toro("Remango_I", C2, 0.05, 0.02, "Puno", b, eje=E2 - S2, aplanar=1.25)
    esfera("Codo_I", E2, (0.034, 0.034, 0.034), "Piel", b, seg=16, anillos=10)
    capsula("Antebrazo_I", E2, W2, 0.034, "Piel", b, r2=0.03)
    _mano_abierta("Mano_I", W2, (0.3, -0.12, 1.0), (0, 1, 0), "Piel", b, pulgar_hacia=(-1, 0, 0))
    # Pulseras: roja, amarilla y blanca + dije plateado
    pu = vacio("Pulseras", p)
    d = (W2 - E2).normalized()
    for i, c in enumerate(("Rojo", "Amarillo", "Blanco")):
        toro(f"Pulsera_{c}", W2 - d * (0.006 + i * 0.012), 0.031, 0.0058, c, pu, eje=d, seg_tubo=10)
    esfera("Pulsera_Dije", W2 - d * 0.03 + Vector((0.0, -0.033, 0.0)), (0.006, 0.004, 0.006), "Metal", pu, seg=12, anillos=8)
    return b


# ------------------------------------------------------------------ cabeza --
def crear_cabeza(p):
    c = vacio("Cabeza", p)

    def achatar(v):                     # base de la cabeza algo achatada y mejillas llenas
        if v.z < 0:
            v.z *= 0.88
            v.x *= 1.0 + 0.05 * math.sin(-v.z * math.pi)
        return v
    cab = esfera("Cabeza_Base", CENTRO_CABEZA, CRANEO, "Piel", c, seg=40, anillos=24, deformar=achatar)
    for s in (-1, 1):
        esfera(f"Oreja_{s}", (s * 0.186, 0.012, 0.672), (0.036, 0.048, 0.026), "Piel", c,
               rot=orientar((s, -0.2, 0)))
        esfera(f"Oreja_Hueco_{s}", (s * 0.204, 0.006, 0.672), (0.022, 0.03, 0.008), "Piel_Sombra", c,
               rot=orientar((s, -0.2, 0)))
    return cab


def _superficie(cab, x, z, salida=0.0):
    """Punto de la cara (raycast desde el frente) en coordenadas del personaje."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((x, -1.0, z)) - cab.location
    ok, loc, nor, _ = cab.evaluated_get(dg).ray_cast(o, Vector((0, 1, 0)))
    if not ok:
        return Vector((x, -CRANEO.y, z)), Vector((0, -1, 0))
    return loc + cab.location + nor * salida, nor


def crear_cara(p, cab):
    f = vacio("Cara", p)

    def calco(nombre, x, z, radios, mat, salida=0.0, deformar=None, seg=24):
        pos, nor = _superficie(cab, x, z, salida)
        return esfera(nombre, pos, radios, mat, f, rot=Vector((0, -1, 0)).rotation_difference(nor),
                      seg=seg, anillos=12, deformar=deformar)

    for s in (-1, 1):
        x = s * 0.094
        # Ojos grandes y brillantes
        calco(f"Ojo_Blanco_{s}", x, 0.69, (0.045, 0.006, 0.05), "Ojo_Blanco", 0.0)
        calco(f"Iris_{s}", x - s * 0.002, 0.692, (0.037, 0.006, 0.043), "Iris", 0.0032)
        calco(f"Pupila_{s}", x - s * 0.002, 0.694, (0.022, 0.005, 0.026), "Pupila", 0.0055)
        calco(f"Brillo_{s}", x + 0.014, 0.71, (0.012, 0.004, 0.013), "Brillo", 0.0085, seg=14)
        calco(f"Brillo_Peq_{s}", x - 0.014, 0.673, (0.006, 0.003, 0.006), "Brillo", 0.008, seg=12)
        # Línea de pestañas superior (gruesa hacia fuera)
        a, _ = _superficie(cab, x - s * 0.046, 0.703, 0.006)
        m, _ = _superficie(cab, x + s * 0.002, 0.752, 0.007)
        e, _ = _superficie(cab, x + s * 0.05, 0.71, 0.006)
        gajo(f"Pestanas_{s}", (a, m, e), 0.0075, "Pestana", f, plano=0.8, punta=0.75, centro=CENTRO_CABEZA, anillos=10, lados=8)
        # Cejas gruesas
        a, _ = _superficie(cab, s * 0.048, 0.774, 0.006)
        m, _ = _superficie(cab, s * 0.092, 0.795, 0.008)
        e, _ = _superficie(cab, s * 0.136, 0.774, 0.006)
        gajo(f"Ceja_{s}", (a, m, e), 0.012, "Pelo", f, plano=0.55, punta=0.55, centro=CENTRO_CABEZA, anillos=10, lados=8)
        # Rubor
        calco(f"Rubor_{s}", s * 0.132, 0.632, (0.026, 0.004, 0.015), "Rubor", -0.0005)
    calco("Nariz", 0, 0.648, (0.013, 0.011, 0.01), "Piel_Sombra", 0.0)

    def boca_d(v):                      # forma de "D": borde superior recto, abajo redondo
        if v.z > 0:
            v.z *= 0.22
        return v
    calco("Boca", 0, 0.603, (0.044, 0.006, 0.034), "Boca", 0.0, deformar=boca_d)
    calco("Lengua", 0, 0.585, (0.027, 0.004, 0.013), "Lengua", 0.0035)
    pos, nor = _superficie(cab, 0, 0.606, 0.0035)
    caja_suave("Dientes", pos, (0.064, 0.005, 0.009), "Dientes", f, radio=0.003,
               rot=Vector((0, -1, 0)).rotation_difference(nor))
    return f


# ----------------------------------------------------------------- cabello --
def _cuero(az, el, extra=0.0):
    """Punto sobre el cuero cabelludo: az=0 frente (-Y), az=90 izquierda (+X); el en grados."""
    a, e = math.radians(az), math.radians(el)
    c = CENTRO_CABEZA + Vector((0, 0.008, 0.012))
    return c + Vector(((CRANEO.x + 0.012 + extra) * math.cos(e) * math.sin(a),
                       -(CRANEO.y + 0.012 + extra) * math.cos(e) * math.cos(a),
                       (CRANEO.z + 0.012 + extra) * math.sin(e)))


def _mechon(nombre, g, az, el_raiz, el_punta, r=0.066, giro=0.0, vuelo=0.02, abultar=0.045, mat="Pelo"):
    p0 = _cuero(az, el_raiz, 0.018)
    p1 = _cuero(az + giro * 0.4, (el_raiz + el_punta) / 2, abultar)
    p2 = _cuero(az + giro, el_punta, vuelo)
    return gajo(nombre, (p0, p1, p2), r, mat, g, plano=0.5, punta=0.24,
                centro=CENTRO_CABEZA + Vector((0, 0.008, 0.012)))


def crear_cabello(p):
    """Cabello de gajos gruesos sobre un casco base recortado en la línea del pelo."""
    g = vacio("Cabello", p)

    casco = esfera("Cabello_Casco", CENTRO_CABEZA + Vector((0, 0.008, 0.012)),
                   CRANEO + Vector((0.016, 0.016, 0.016)), "Pelo", g, seg=40, anillos=24)
    # quita la parte de la cara: la línea del pelo baja de la frente (30°) a la nuca (-50°)
    bm = bmesh.new()
    bm.from_mesh(casco.data)
    borrar = []
    for v in bm.verts:
        r = CRANEO + Vector((0.016, 0.016, 0.016))
        u = Vector((v.co.x / r.x, v.co.y / r.y, v.co.z / r.z)).normalized()
        az = abs(math.degrees(math.atan2(u.x, -u.y)))
        el = math.degrees(math.asin(max(-1.0, min(1.0, u.z))))
        limite = 30 - 38 * az / 90 if az <= 90 else -8 - 42 * (az - 90) / 90
        if el < limite:
            borrar.append(v)
    bmesh.ops.delete(bm, geom=borrar, context="VERTS")
    bm.to_mesh(casco.data)
    bm.free()
    m = casco.modifiers.new("Solidify", "SOLIDIFY")
    m.thickness, m.offset = 0.012, -1
    casco.modifiers.move(len(casco.modifiers) - 1, 0)

    # Flequillo: gajos que caen sobre la frente
    for i, (az, el_p, r, giro) in enumerate(((-66, -6, 0.074, -12), (-45, 9, 0.076, -8), (-25, 4, 0.074, -4),
                                             (-5, -7, 0.078, 7), (15, 8, 0.074, 3), (35, 2, 0.076, 9),
                                             (56, -4, 0.074, 12))):
        _mechon(f"Flequillo_{i}", g, az, 58, el_p, r, giro, vuelo=0.008, abultar=0.042)
    # Laterales: caen sobre las sienes y por encima de las orejas, con las puntas hacia fuera
    for s in (-1, 1):
        for i, (az, el_r, el_p, giro, vuelo) in enumerate(((76, 52, -16, 10, 0.05), (98, 55, -9, 12, 0.085),
                                                           (122, 50, -22, 10, 0.08))):
            _mechon(f"Lateral_{s}_{i}", g, s * az, el_r, el_p, 0.07, s * giro, vuelo=vuelo, abultar=0.06)
        for i, (az, giro) in enumerate(((88, 14), (110, 12))):       # segunda capa: volumen a los lados
            _mechon(f"Volumen_{s}_{i}", g, s * az, 28, -6, 0.064, s * giro, vuelo=0.1, abultar=0.075)
    # Capa superior: gajos que salen de la coronilla en abanico
    for i, az in enumerate(range(0, 360, 36)):
        _mechon(f"Coronilla_{i}", g, az + 8, 84, 36, 0.072, 14, vuelo=0.055, abultar=0.06)
    # Parte de atrás: dos filas de gajos con puntas hacia abajo
    for i, az in enumerate((132, 156, 180, 204, 228)):
        _mechon(f"Nuca_Alta_{i}", g, az, 62, -8, 0.072, 8 if i % 2 else -8, vuelo=0.07, abultar=0.065)
    for i, az in enumerate((118, 142, 166, 192, 216, 242)):
        _mechon(f"Nuca_{i}", g, az, 25, -42, 0.068, 6 if i % 2 else -6, vuelo=0.045, abultar=0.05)
    # Mechones de punta hacia arriba en la coronilla
    cima = _cuero(0, 90, 0.0)
    for i, (dx, dy, alto) in enumerate(((-0.03, 0.02, 0.05), (0.02, 0.0, 0.06), (0.06, 0.05, 0.045), (-0.065, 0.07, 0.04))):
        base = cima + Vector((dx * 0.6, dy * 0.6 + 0.02, -0.03))
        gajo(f"Remolino_{i}", (base, base + Vector((dx * 0.5, dy * 0.3 - 0.01, alto)),
                               base + Vector((dx * 1.2, dy * 0.8 + 0.015, alto * 1.25))),
             0.03, "Pelo", g, plano=0.7, punta=0.2, centro=CENTRO_CABEZA)
    return g


def crear_gafas(p):
    """Gafas de sol de marco grueso descansando sobre el pelo, inclinadas hacia atrás."""
    g = vacio("Gafas", p)
    centro = Vector((0, -0.192, 0.925))
    normal = Vector((0, -1, 0.7)).normalized()      # el frente mira hacia delante y arriba
    arriba = Vector((0, 0.7, 1)).normalized()
    for s in (-1, 1):
        c = centro + Vector((s * 0.096, 0, 0))
        caja_suave(f"Marco_{s}", c, (0.176, 0.032, 0.118), "Gafa", g, radio=0.032, rot=_rot_gafa(normal, arriba))
        caja_suave(f"Lente_{s}", c + normal * 0.013, (0.146, 0.01, 0.088), "Lente", g, radio=0.022,
                   rot=_rot_gafa(normal, arriba))
    caja_suave("Puente", centro + arriba * 0.03, (0.05, 0.024, 0.022), "Gafa", g, radio=0.009,
               rot=_rot_gafa(normal, arriba))
    for s in (-1, 1):                                     # patillas sobre el pelo, hacia atrás
        a = centro + Vector((s * 0.18, 0.03, 0.01))
        capsula(f"Patilla_{s}", a, a + Vector((s * 0.045, 0.2, -0.08)), 0.011, "Gafa", g)
    return g


def _rot_gafa(normal, arriba):
    """Orienta una caja: su eje Y (grosor) a lo largo de 'normal' y su Z (alto) hacia 'arriba'."""
    y = normal.normalized()
    z = (arriba - y * arriba.dot(y)).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()


def crear_personaje(raiz):
    p = vacio("Personaje", raiz)
    p.rotation_euler[2] = ROT_PERSONAJE
    crear_piernas(p)
    crear_torso(p)
    crear_brazos(p)
    cab = crear_cabeza(p)
    crear_cara(p, cab)
    crear_cabello(p)
    crear_gafas(p)
    return p


# =============================================================================
#  ESTUDIO: ciclorama degradado, softboxes y cámara de retrato
# =============================================================================
def crear_ciclorama():
    """Fondo infinito curvo con degradado gris-azul (más oscuro abajo, claro arriba)."""
    piso, R, y0 = -0.045, 1.1, 1.0
    perfil = [(-6.0, piso), (y0, piso)]
    for k in range(1, 13):
        a = math.pi / 2 * k / 12
        perfil.append((y0 + R * math.sin(a), piso + R - R * math.cos(a)))
    perfil.append((y0 + R, 6.0))
    bm = bmesh.new()
    filas = [[bm.verts.new((x, y, z)) for (y, z) in perfil] for x in (-7.0, 7.0)]
    for i in range(len(perfil) - 1):
        bm.faces.new((filas[0][i], filas[1][i], filas[1][i + 1], filas[0][i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _objeto("Ciclorama", bm, "Ciclorama", None, coleccion="Chibi_Estudio")
    subdividir(o, 1, 2)
    # Degradado: color por altura (gris azulado abajo → casi blanco arriba)
    nt = MATS["Ciclorama"].node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rampa = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mapa = nt.nodes.new("ShaderNodeMapRange")
    mapa.inputs["From Min"].default_value, mapa.inputs["From Max"].default_value = -0.05, 2.4
    nt.links.new(sep.outputs["Z"], mapa.inputs["Value"])
    nt.links.new(mapa.outputs["Result"], rampa.inputs["Fac"])
    rampa.color_ramp.elements[0].color = (*_lin("#a6b0bd"), 1)
    rampa.color_ramp.elements[1].color = (*_lin("#d6dce3"), 1)
    b.inputs["Base Color"].default_value = (*_lin("#69717b"), 1)        # recibe luz y sombras suaves
    nt.links.new(rampa.outputs["Color"], b.inputs["Emission Color"])    # el degradado lo da la emisión
    b.inputs["Emission Strength"].default_value = 0.8
    return o


def configurar_luces(objetivo=(0, 0, 0.5)):
    """Softboxes: Key (frente/arriba-izquierda), Fill tenue (derecha) y Rim de contra (pelo)."""
    def softbox(nombre, loc, energia, tam, color, forma="RECTANGLE", tam_y=None, apunta=objetivo):
        d = bpy.data.lights.new(nombre, "AREA")
        d.energy, d.color, d.shape = energia, color, forma
        d.size = tam
        if forma == "RECTANGLE":
            d.size_y = tam_y or tam
        o = bpy.data.objects.new(nombre, d)
        o.location = loc
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (Vector(apunta) - Vector(loc)).to_track_quat("-Z", "Y")
        _coleccion("Chibi_Estudio").objects.link(o)
        return o
    softbox("Softbox_Key", (-1.7, -2.2, 2.2), 110, 1.4, (1.0, 0.97, 0.93), tam_y=1.0)
    softbox("Softbox_Fill", (2.3, -1.7, 0.9), 30, 1.6, (0.92, 0.95, 1.0), forma="DISK")
    softbox("Softbox_Rim", (0.75, 1.05, 2.3), 170, 0.7, (1.0, 0.97, 0.94), tam_y=1.4, apunta=(0, 0, 0.82))


def configurar_camara(objetivo=(0.0, 0.0, 0.475)):
    d = bpy.data.cameras.new("Camara_85mm")
    d.lens, d.sensor_width = 85, 36
    d.clip_start, d.clip_end = 0.1, 50
    cam = bpy.data.objects.new("Camara_85mm", d)
    _coleccion("Chibi_Estudio").objects.link(cam)
    cam.location = (-0.32, -3.2, 0.82)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(objetivo) - cam.location).to_track_quat("-Z", "Y")
    bpy.context.scene.camera = cam
    return cam


def configurar_render(ancho=1200, alto=1500):
    sc = bpy.context.scene
    motores = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in motores else "BLENDER_EEVEE"
    for attr, val in (("taa_render_samples", 96), ("use_raytracing", True), ("use_shadows", True),
                      ("shadow_ray_count", 3), ("shadow_step_count", 12), ("use_gtao", True)):
        if hasattr(sc.eevee, attr):
            setattr(sc.eevee, attr, val)
    sc.render.resolution_x, sc.render.resolution_y = ancho, alto
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = bpy.data.worlds.get("Mundo_Estudio") or bpy.data.worlds.new("Mundo_Estudio")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (*_lin("#dde3ea"), 1)
    bg.inputs[1].default_value = 0.2


# =============================================================================
#  SUAVIZADO, LIMPIEZA, EXPORTACIÓN Y MAIN
# =============================================================================
def suavizar_todo(objetos):
    """bpy.ops.object.shade_smooth() sobre todas las mallas (con respaldo por datos)."""
    mallas = [o for o in objetos if o.type == "MESH"]
    try:
        bpy.ops.object.select_all(action="DESELECT")
        for o in mallas:
            o.select_set(True)
        bpy.context.view_layer.objects.active = mallas[0]
        bpy.ops.object.shade_smooth()
    except Exception as err:                      # sin contexto de UI
        print("shade_smooth por datos:", err)
        for o in mallas:
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
            o.data.update()
    bpy.ops.object.select_all(action="DESELECT")


def limpiar_escena():
    for raiz in ("Escena_Chibi", "Escena_Rodrigo"):
        o = bpy.data.objects.get(raiz)
        if o:
            for h in [o] + list(o.children_recursive):
                bpy.data.objects.remove(h, do_unlink=True)
    for c in ("Rodrigo_Chibi", "Chibi_Estudio", "Rodrigo_Stylized", "Rodrigo_Voxel", "RodrigoVoxel"):
        col = bpy.data.collections.get(c)
        if col:
            for o in list(col.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(col)
    for n in ("Key_Light", "Fill_Light", "Rim_Light", "Camara_Iso", "Cube", "Light", "Camera"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    for bloque in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras):
        for d in list(bloque):
            if d.users == 0:
                bloque.remove(d)


def exportar_glb(ruta, subdiv_web=1):
    """Exporta solo la figura y la peana (sin estudio). subdiv_web = nivel de Subdivision aplicado."""
    raiz = bpy.data.objects["Escena_Chibi"]
    for o in raiz.children_recursive:
        for m in o.modifiers:
            if m.type == "SUBSURF":
                m.levels = min(m.levels, subdiv_web)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [raiz] + list(raiz.children_recursive):
        o.select_set(True)
    bpy.context.view_layer.objects.active = raiz
    bpy.ops.export_scene.gltf(filepath=ruta, use_selection=True, export_format="GLB", export_yup=True,
                              export_apply=True, export_materials="EXPORT", export_normals=True,
                              export_texcoords=False, export_animations=False, export_cameras=False,
                              export_lights=False)
    bpy.ops.object.select_all(action="DESELECT")


def main(png=None, glb=None, blend=None, subdiv_web=0):
    limpiar_escena()
    configurar_materiales()
    raiz = vacio("Escena_Chibi")
    crear_base(raiz)
    crear_personaje(raiz)
    crear_ciclorama()
    configurar_luces()
    configurar_camara()
    configurar_render()
    objetos = [raiz] + list(raiz.children_recursive) + list(_coleccion("Chibi_Estudio").objects)
    suavizar_todo(objetos)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mallas = [o for o in raiz.children_recursive if o.type == "MESH"]
    tris = sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons) for o in mallas)
    print(f"Chibi creado: {len(mallas)} mallas, ~{tris} triángulos (vista)")
    if blend:
        bpy.ops.wm.save_as_mainfile(filepath=blend, copy=True)
        print("BLEND:", blend)
    if png:
        bpy.context.scene.render.filepath = png
        bpy.ops.render.render(write_still=True)
        print("Render:", png)
    if glb:                                    # al final: baja la subdivisión para la web
        exportar_glb(glb, subdiv_web)
        print("GLB:", glb)

if __name__ == "__main__":
    main()
